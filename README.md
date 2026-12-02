# Library Desk Cloud

## Project Overview

Library Desk Cloud is our group project for managing equipment loans at a university library. Students can sign in with their student ID, see what’s available, and borrow or return items like power banks, cameras, and study room keys.

## Tools and Technologies

- **Python 3** for the backend services.
- **Boto3 and Amazon DynamoDB** for storing student records and tracking equipment loans.
- **Amazon EC2** for hosting the backend services.
- **Git and GitHub** to track progress and work together on separate branches.

## Team Members and Roles

| Team member | Role |
| --- | --- |
| Ria | Auth Service (8001) and the shared DynamoDB code |
| Sam | Loans Service (8002) and Borrow / Return Service (8003) |
| Vaishvi | Frontend and connecting it to the backend services |

## Branching Strategy

We work on separate branches and merge each contribution into `main` when it is ready.

| Branch | Team member | Purpose |
| --- | --- | --- |
| `feat/db-auth` | Ria | Authentication service and shared DynamoDB integration |
| `sam` | Sam | Loans Service and Borrow / Return Service |
| `feat/desk-actions-frontend` | Vaishvi | Frontend development, integration with the three backend services, automatic refresh and service-specific error handling |
| `main` | All team members | Combined and integrated project |

The frontend branch was created from `main` to build on the combined backend services.
