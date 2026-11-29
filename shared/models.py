from pydantic import BaseModel


class Item(BaseModel):
    item_id: str
    title: str
    available: bool


class Loan(BaseModel):
    loan_id: int
    item_id: str
    title: str
    student_id: str
    borrowed_at: str
    returned_at: str | None
