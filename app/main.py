from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(title="Wiremit Money Transfer API")


class TransferPreview(BaseModel):
    sender_name: str = Field(..., min_length=2)
    receiver_name: str = Field(..., min_length=2)
    amount: float = Field(..., gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "wiremit-transfers-api"}


@app.post("/transfers/preview")
def preview_transfer(payload: TransferPreview) -> dict[str, object]:
    return {
        "valid": True,
        "from": payload.sender_name,
        "to": payload.receiver_name,
        "amount": payload.amount,
        "currency": payload.currency.upper(),
    }
