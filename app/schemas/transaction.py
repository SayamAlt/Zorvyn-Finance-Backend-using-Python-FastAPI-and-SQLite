from pydantic import BaseModel, ConfigDict
from datetime import date as date_type
from typing import Optional

class TransactionBase(BaseModel):
    amount: float
    type: str # income, expense
    category: str
    date: date_type
    description: Optional[str] = None

class TransactionCreate(TransactionBase):
    pass

class TransactionUpdate(BaseModel):
    amount: Optional[float] = None
    type: Optional[str] = None
    category: Optional[str] = None
    date: Optional[date_type] = None
    description: Optional[str] = None

class TransactionOut(TransactionBase):
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)

class FinanceSummary(BaseModel):
    total_income: float
    total_expenses: float
    current_balance: float
    category_breakdown: dict
    monthly_totals: dict
    recent_activity: list[TransactionOut]
