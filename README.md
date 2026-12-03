# Library Desk Cloud

## Project Overview

Library Desk Cloud is a group project for managing equipment loans at a university library. Students can sign in with their student ID, view available equipment and their current loans, and borrow or return items such as power banks, cameras and study room keys.

Two library desks run simultaneously using the same backend services and database. The application demonstrates microservice architecture, persistent cloud storage and service-level fault isolation.

## Tools and Technologies

- **Python 3 and ThreadingHTTPServer** — independently running backend HTTP services.
- **HTML, CSS and JavaScript** — browser-based frontend for both library desks.
- **REST-style HTTP APIs and JSON** — communication between the frontend and backend.
- **Amazon EC2** — hosting the frontend and backend processes.
- **Amazon DynamoDB and Boto3** — persistent storage and access to AWS from Python.
- **AWS IAM** — permissions for accessing DynamoDB from EC2.
- **Browser localStorage** — remembers the signed-in student ID separately for each desk's browser origin.
- **Git and GitHub** — version control and collaboration through separate branches.

## System Architecture

The application runs on a single EC2 instance with three independent backend processes and two copies of the frontend. The browser communicates directly with each backend service through HTTP requests. Each backend uses the shared Python database module (`shared/db.py`) to access DynamoDB, which is hosted separately as an AWS managed service.

```mermaid
flowchart TD
    A[Browser - Desk A] --> F1
    B[Browser - Desk B] --> F2
    subgraph EC2[Amazon EC2]
        F1[Desk A :8081]
        F2[Desk B :8082]
        F1 --> AUTH[Authentication :8001]
        F1 --> LOANS[Loans :8002]
        F1 --> ACTIONS[Borrow / Return :8003]
        F2 --> AUTH
        F2 --> LOANS
        F2 --> ACTIONS
        AUTH --> DB[Shared database access code]
        LOANS --> DB
        ACTIONS --> DB
    end
    DB --> D[(Amazon DynamoDB)]
    D --- S[LibraryStudents]
    D --- L[LibraryLoans]
```

The shared database module is imported into the backend processes; it is not a separate running service or database. The two frontend ports represent separate desk interfaces, not replicas behind a load balancer.

## Microservices and Responsibilities

| Service | Port | Responsibilities | API endpoints |
| --- | --- | --- | --- |
| Authentication | 8001 | Records student sign-ins and retrieves student sessions. | `POST /signin`, `GET /session` |
| Loans | 8002 | Retrieves the equipment catalog and current student loans. | `GET /items`, `GET /loans` |
| Borrow / Return | 8003 | Updates equipment availability and checks borrowing and return conditions. | `POST /borrow`, `POST /return` |

Each backend service also provides a `GET /health` endpoint to indicate that its HTTP server is responding.

The same frontend (`frontend/index.html`) is served on ports **8081** and **8082** to represent Desk A and Desk B. Both desks access the same backend and database.

## Database Structure and Persistence

The application uses Amazon DynamoDB in the `eu-north-1` region by default. It contains two tables:

| Table | Partition key | Stored information |
| --- | --- | --- |
| `LibraryStudents` | `student_id` (String) | Student name, sign-in status and sign-in timestamp. |
| `LibraryLoans` | `item_id` (String) | Equipment title, category, availability status, current holder and last update timestamp. |

Student records and current loan information are stored in DynamoDB rather than in the backend processes' memory. Restarting a desk or backend process therefore does not delete these records. The browser remembers the student ID using localStorage, and the Authentication Service can retrieve the corresponding record from DynamoDB.

## Team Members and Contributions

| Team member | Responsibilities and completed work |
| --- | --- |
| Ria | Set up Amazon EC2 and DynamoDB, deployed the application, and conducted end-to-end testing. |
| Sam | Developed the backend microservices (ports 8001–8003), implemented the DynamoDB logic, and managed the GitHub repository and README. |
| Vaishvi | Developed the multi desk frontend and created the presentation slides. |

## Branching Strategy

The team worked on separate branches and integrated the contributions into `main`. The original branch assignments are listed below; the final team contributions are described above.

| Branch | Team member | Purpose |
| --- | --- | --- |
| `feat/db-auth` | Ria | Initial Authentication Service and shared DynamoDB integration. |
| `sam` | Sam | Loans Service, Borrow / Return Service and backend database logic. |
| `feat/desk-actions-frontend` | Vaishvi | Developed the multi desk frontend and created the presentation slides. |
| `main` | All team members | Final integrated application. |

The frontend branch was created from `main` to build on the combined backend services.
