from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

# ----- Users -----
class UserCreate(BaseModel):
    id: str = Field(min_length=1, max_length=64)
    display_name: str | None = None


class UserOut(BaseModel):
    id: str
    display_name: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class BalanceOut(BaseModel):
    user_id: str
    balance: int
    currency_minor_units: bool = True


# ----- Sales -----
class SaleCreate(BaseModel):
    user_id: str
    brand: str
    earning: int = Field(ge=1)


class SaleOut(BaseModel):
    id: int
    user_id: str
    brand: str
    earning: int
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ----- Reconciliation -----
class ReconcileItem(BaseModel):
    sale_id: int
    decision: Literal["approved", "rejected"]


class ReconcileRequest(BaseModel):
    items: list[ReconcileItem]


class ReconcileResult(BaseModel):
    sale_id: int
    ok: bool
    error: str | None = None


class ReconcileResponse(BaseModel):
    results: list[ReconcileResult]


# ----- Advance payouts -----
class AdvanceRunResponse(BaseModel):
    batch_id: str
    sales_processed: int
    total_advance_paid: int


# ----- Withdrawals -----
class WithdrawalCreate(BaseModel):
    user_id: str
    amount: int = Field(ge=1)


class WithdrawalOut(BaseModel):
    id: int
    user_id: str
    amount: int
    status: str
    reference: str | None
    failure_reason: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class WithdrawalMarkSuccess(BaseModel):
    reference: str | None = None


class WithdrawalMarkFailed(BaseModel):
    status: Literal["failed", "cancelled", "rejected"] = "failed"
    reason: str | None = None
