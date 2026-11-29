# Library Desk Cloud

The **Loans Service** lists the catalog and a student's active loans. The
**Borrow / Return Service** records checkouts and returns. They run on separate
ports and share one SQLite file for local development.

## Run the browser demo

From the repository root with Python 3.11 or later, install the dependencies in
your Python environment.

```sh
python -m pip install -r requirements.txt
```

Run each command in a separate terminal from the repository root, using the same
Python environment in all three.

```sh
LIBRARY_DEMO_MODE=1 python -m services.loans_service
LIBRARY_DEMO_MODE=1 python -m services.desk_actions
python demo.py
```

In Windows PowerShell, set `$env:LIBRARY_DEMO_MODE = "1"` on its own line before
running each service command.

Open [the library desk](http://127.0.0.1:8010). Borrow an available title as Sam
and check that it appears under **My loans**. Select **Return** and the
catalog will show the title as available again. You can switch to Alex to see
that each student has a separate loan list.

Demo mode creates `instance/library-demo.sqlite3` with sample books and accepts
the demo sessions `demo-sam` and `demo-alex`.

## API

| Service | Port | Method and route | Result |
| --- | --- | --- | --- |
| Loans | 8002 | `GET /items` | Catalog and availability |
| Loans | 8002 | `GET /loans/me` | The signed-in student's active loans |
| Borrow / Return | 8003 | `POST /borrow` | Opens a loan for a JSON `item_id` |
| Borrow / Return | 8003 | `POST /return` | Closes the student's loan for a JSON `loan_id` |

Both services expose interactive API docs at `/docs`. Every route above except
`GET /items` requires an `Authorization: Bearer <session-token>` header. A
second checkout of the same copy or a repeated return receives `409 Conflict`.

With demo mode off, the services validate the session by forwarding the bearer
token to `GET http://127.0.0.1:8001/session`. The Auth Service should return a
JSON object with a `student_id` for an authenticated session. Set
`LIBRARY_AUTH_SESSION_URL` to use a different endpoint. The default database
outside demo mode is `instance/library.sqlite3`. Use the same
`LIBRARY_DB_PATH` in both services to change it. The storage operations are in
`shared/db.py` for the later DynamoDB integration.
