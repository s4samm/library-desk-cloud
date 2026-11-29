# Library Desk Cloud

## Project overview

Library Desk Cloud is a campus equipment lending system. Students can sign in,
check which items are available, see their loans, and borrow or return equipment.
The Auth, Loans, and Borrow / Return services run independently and share the same
DynamoDB tables. The frontend can call each service on its own port.

## Run the backend

Start each service in its own terminal from the project root.

```sh
python -m pip install -r requirements.txt
```

| Service | Port | Start command |
| --- | --- | --- |
| Auth | 8001 | `python -m services.auth_service` |
| Loans | 8002 | `python -m services.loans_service` |
| Borrow / Return | 8003 | `python -m services.desk_actions` |

On EC2, use the instance's address and the matching service port in the frontend.
The instance's security group also needs to allow connections from the intended
clients.

Boto3 uses your configured AWS credentials. The region defaults to
`eu-north-1` and can be set with `AWS_REGION`. The DynamoDB tables are
`LibraryStudents` with a string partition key `student_id`, and `LibraryLoans`
with a string partition key `item_id`. Auth seeds the starter equipment when
it starts.

## API

| Port | Request | Body or result |
| --- | --- | --- |
| 8001 | `POST /signin` | Send `student_id` and an optional `name` |
| 8001 | `GET /session?student_id=S1001` | Look up a student |
| 8002 | `GET /items` | List equipment and its availability |
| 8002 | `GET /loans?student_id=S1001` | List the items that student has borrowed |
| 8003 | `POST /borrow` | Send `item_id` and `student_id` |
| 8003 | `POST /return` | Send `item_id` and `student_id` |

All three services have a `GET /health` endpoint. For a full check, sign in as
`S1001`, borrow `CAM-01`, and check that it appears in that student's loans.
Return the item and check that it is available again. A second checkout of an
item already on loan gets a conflict response. A return must include the
student ID recorded as the current holder.
