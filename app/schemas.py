from pydantic import BaseModel, ConfigDict, Field


class TransferCreate(BaseModel):
    customerId: int = Field(..., gt=0)
    recipientId: int = Field(..., gt=0)
    amount: float = Field(...)


class TransferResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    recipient_id: int
    amount: float
    fee: float
    total: float
    status: str
    created_at: str
