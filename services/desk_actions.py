from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StringConstraints

from services import lifespan
from shared import db
from shared.auth import require_student
from shared.config import DESK_PORT
from shared.models import Loan


app = FastAPI(title="Borrow / Return Service", lifespan=lifespan)


class BorrowRequest(BaseModel):
    item_id: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=128)]


class ReturnRequest(BaseModel):
    loan_id: Annotated[int, Field(strict=True, gt=0, le=2**63 - 1)]


@app.exception_handler(db.NotFoundError)
async def not_found(_request: Request, exc: db.NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(db.ConflictError)
async def conflict(_request: Request, exc: db.ConflictError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.post("/borrow", response_model=Loan, status_code=201)
def borrow(
    body: BorrowRequest, student_id: Annotated[str, Depends(require_student)]
) -> dict:
    return db.borrow_item(body.item_id, student_id)


@app.post("/return", response_model=Loan)
def return_item(
    body: ReturnRequest, student_id: Annotated[str, Depends(require_student)]
) -> dict:
    return db.return_loan(body.loan_id, student_id)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=DESK_PORT)
