# Library Desk Cloud

## Project Overview

Library Desk Cloud is our group project for managing equipment loans at a university library. Students can sign in with their student ID, see what’s available, and borrow or return items like power banks, cameras, and study room keys.

## Tools and Technologies

- **Python 3** for the backend services.
- **Boto3 and Amazon DynamoDB** for storing student records and tracking equipment loans.
- **Amazon EC2** for hosting the backend services.
- **Git and GitHub** to track progress and work together on separate branches.

## Team Members and Contributions

| Team member | Responsibilities and completed work |
| --- | --- |
| Ria | Set up Amazon EC2 and DynamoDB, deployed the application, and conducted end-to-end testing. |
| Sam | Developed the backend microservices (ports 8001–8003), implemented the DynamoDB logic, and managed the GitHub repository and README. |
| Vaishvi | Developed the multi-desk frontend (ports 8081–8082) and created the presentation slides. |

## Branching Strategy

We work on separate branches and merge each contribution into `main` when it is ready. The table below records the original branch assignments; the final team contributions are listed above.

| Branch | Team member | Purpose |
| --- | --- | --- |
| `feat/db-auth` | Ria | Authentication service and shared DynamoDB integration |
| `sam` | Sam | Loans Service and Borrow / Return Service |
| `feat/desk-actions-frontend` | Vaishvi | Frontend development, integration with the three backend services, automatic refresh and service-specific error handling |
| `main` | All team members | Combined and integrated project |

The frontend branch was created from `main` to build on the combined backend services.
