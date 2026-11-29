from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI

from services import lifespan
from shared import db
from shared.auth import require_student
from shared.config import LOANS_PORT
from shared.models import Item, Loan


app = FastAPI(title="Loans Service", lifespan=lifespan)


@app.get("/items", response_model=list[Item])
def items() -> list[dict]:
    return db.list_items()


@app.get("/loans/me", response_model=list[Loan])
def my_loans(student_id: Annotated[str, Depends(require_student)]) -> list[dict]:
    return db.list_active_loans(student_id)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=LOANS_PORT)
