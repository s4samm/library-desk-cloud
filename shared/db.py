import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone

from shared.config import DB_PATH, DEMO_MODE


class NotFoundError(LookupError):
    pass


class ConflictError(Exception):
    pass


_DEMO_ITEMS = (
    ("book-001", "The Hobbit"),
    ("book-002", "A Brief History of Time"),
    ("book-003", "Pride and Prejudice"),
    ("book-004", "The Odyssey"),
)

_LOAN_DETAILS = """
    SELECT loans.loan_id, loans.item_id, items.title, loans.student_id,
           loans.borrowed_at, loans.returned_at
    FROM loans
    JOIN items ON items.item_id = loans.item_id
"""


@contextmanager
def _connection():
    with closing(sqlite3.connect(DB_PATH, timeout=10)) as connection:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            yield connection


def initialize() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with _connection() as connection:
        connection.executescript(
            """
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS items (
                item_id TEXT PRIMARY KEY NOT NULL,
                title TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS loans (
                loan_id INTEGER PRIMARY KEY,
                item_id TEXT NOT NULL REFERENCES items(item_id),
                student_id TEXT NOT NULL,
                borrowed_at TEXT NOT NULL,
                returned_at TEXT
            );
            CREATE UNIQUE INDEX IF NOT EXISTS one_active_loan_per_item
            ON loans (item_id) WHERE returned_at IS NULL;
            CREATE INDEX IF NOT EXISTS active_loans_by_student
            ON loans (student_id, loan_id) WHERE returned_at IS NULL;
            """
        )
        if DEMO_MODE:
            connection.executemany(
                """
                INSERT INTO items (item_id, title) VALUES (?, ?)
                ON CONFLICT (item_id) DO NOTHING
                """,
                _DEMO_ITEMS,
            )


def list_items() -> list[dict]:
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT items.item_id, items.title, NOT EXISTS (
                SELECT 1 FROM loans
                WHERE loans.item_id = items.item_id AND loans.returned_at IS NULL
            ) AS available
            FROM items
            ORDER BY items.title, items.item_id
            """
        ).fetchall()
    return [
        {"item_id": row["item_id"], "title": row["title"], "available": bool(row["available"])}
        for row in rows
    ]


def list_active_loans(student_id: str) -> list[dict]:
    with _connection() as connection:
        rows = connection.execute(
            _LOAN_DETAILS
            + """
            WHERE loans.student_id = ? AND loans.returned_at IS NULL
            ORDER BY loans.loan_id DESC
            """,
            (student_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def borrow_item(item_id: str, student_id: str) -> dict:
    with _connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        item = connection.execute(
            "SELECT title FROM items WHERE item_id = ?", (item_id,)
        ).fetchone()
        if item is None:
            raise NotFoundError("Item not found.")

        borrowed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        insert = connection.execute(
            """
            INSERT INTO loans (item_id, student_id, borrowed_at) VALUES (?, ?, ?)
            ON CONFLICT (item_id) WHERE returned_at IS NULL DO NOTHING
            """,
            (item_id, student_id, borrowed_at),
        )
        if insert.rowcount == 0:
            raise ConflictError("This item is already on loan.")
        loan = {
            "loan_id": insert.lastrowid,
            "item_id": item_id,
            "title": item["title"],
            "student_id": student_id,
            "borrowed_at": borrowed_at,
            "returned_at": None,
        }
    return loan


def return_loan(loan_id: int, student_id: str) -> dict:
    with _connection() as connection:
        connection.execute("BEGIN IMMEDIATE")
        row = connection.execute(
            _LOAN_DETAILS + " WHERE loans.loan_id = ? AND loans.student_id = ?",
            (loan_id, student_id),
        ).fetchone()
        if row is None:
            raise NotFoundError("Loan not found.")
        if row["returned_at"] is not None:
            raise ConflictError("This loan has already been returned.")

        returned_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        connection.execute(
            "UPDATE loans SET returned_at = ? WHERE loan_id = ?",
            (returned_at, loan_id),
        )
        loan = dict(row)
        loan["returned_at"] = returned_at
    return loan
