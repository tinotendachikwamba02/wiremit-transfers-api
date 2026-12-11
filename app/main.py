from contextlib import asynccontextmanager
from decimal import Decimal
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from pathlib import Path
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db, init_db_from_schema
from app.fees import calculate_fee
from app.models import Customer, Recipient, Transfer
from app.schemas import TransferCreate, TransferResponse

VALID_STATUSES = {"PENDING", "PAID", "FAILED", "CANCELLED"}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db_from_schema()
    yield


app = FastAPI(title="Wiremit Transfers API", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0] if exc.errors() else {}
    message = first_error.get("msg", "Invalid request input.")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": f"Invalid input: {message}"},
    )


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is unreachable.",
        ) from exc
    return {"status": "ok"}


@app.post("/transfers", response_model=TransferResponse, status_code=status.HTTP_201_CREATED)
def create_transfer(payload: TransferCreate, db: Session = Depends(get_db)):
    customer = db.query(Customer).filter(Customer.id == payload.customerId).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Customer {payload.customerId} does not exist.",
        )

    recipient = (
        db.query(Recipient)
        .filter(Recipient.id == payload.recipientId, Recipient.customer_id == payload.customerId)
        .first()
    )
    if not recipient:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Recipient {payload.recipientId} does not belong to customer {payload.customerId}.",
        )

    try:
        fee_decimal = calculate_fee(payload.amount)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    amount_decimal = Decimal(str(payload.amount)).quantize(Decimal("0.01"))
    total_decimal = amount_decimal + fee_decimal

    transfer = Transfer(
        customer_id=payload.customerId,
        recipient_id=payload.recipientId,
        amount=float(amount_decimal),
        fee=float(fee_decimal),
        total=float(total_decimal),
        status="PENDING",
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/transfers/{transfer_id}", response_model=TransferResponse)
def get_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.query(Transfer).filter(Transfer.id == transfer_id).first()
    if not transfer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transfer {transfer_id} not found.",
        )
    return transfer


@app.patch("/transfers/{transfer_id}/cancel", response_model=TransferResponse)
def cancel_transfer(transfer_id: int, db: Session = Depends(get_db)):
    transfer = db.query(Transfer).filter(Transfer.id == transfer_id).first()
    if not transfer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transfer {transfer_id} not found.",
        )
    if transfer.status != "PENDING":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Only PENDING transfers can be cancelled (current status: {transfer.status}).",
        )

    transfer.status = "CANCELLED"
    db.commit()
    db.refresh(transfer)
    return transfer


@app.get("/customers/{customer_id}/transfers", response_model=list[TransferResponse])
def list_customer_transfers(
    customer_id: int,
    status_filter: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer {customer_id} not found.",
        )

    query = db.query(Transfer).filter(Transfer.customer_id == customer_id)
    if status_filter is not None:
        normalized_status = status_filter.upper()
        if normalized_status not in VALID_STATUSES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid status filter. Expected one of: PENDING, PAID, FAILED, CANCELLED.",
            )
        query = query.filter(Transfer.status == normalized_status)

    return query.order_by(Transfer.id.desc()).all()


UI_FILE_PATH = Path(__file__).resolve().parent / "static" / "index.html"


@app.get("/ui", include_in_schema=False)
def transfers_ui():
    return FileResponse(UI_FILE_PATH)


@app.get("/", include_in_schema=False)
def root_redirect():
    return RedirectResponse(url="/ui")
