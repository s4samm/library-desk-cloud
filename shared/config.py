#AWS region (eu-north-1), DynamoDB table names (LibraryStudents, LibraryLoans), and service ports (8001, 8002, 8003).
import os

AWS_REGION = os.getenv("AWS_REGION", "eu-north-1")
STUDENTS_TABLE = "LibraryStudents"
LOANS_TABLE = "LibraryLoans"

AUTH_PORT = 8001
LOANS_PORT = 8002
ACTIONS_PORT = 8003

