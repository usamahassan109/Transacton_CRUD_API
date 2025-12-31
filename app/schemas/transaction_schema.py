from pydantic import BaseModel
from typing import Optional

class TransactionCreate(BaseModel):
    product_name: str
    amount: float


class TransactionUpdate(BaseModel):
    product_name: Optional[str]
    amount: Optional[float]
