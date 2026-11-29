# Library Desk Cloud

Library Desk Cloud is our group project for managing equipment loans at a university library. Students can sign in with their student ID, see what’s available, and borrow or return items like power banks, cameras, and study room keys.

## How the project is split up

The backend has three Python services. Each runs on its own port so the frontend can call it separately.

- **Auth (8001)** handles student sign-in and session lookup.
- **Loans (8002)** shows the equipment catalog and what a student has borrowed.
- **Borrow / Return (8003)** records who borrowed an item and makes it available again when they return it.

The services share two DynamoDB tables, one for student records and one for equipment and its current loan status. The backend uses Boto3 to access DynamoDB and is designed to run on AWS EC2.
