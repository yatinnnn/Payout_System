from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import WithdrawalStatus
from app.schemas import (
    WithdrawalCreate,
    WithdrawalMarkFailed,
    WithdrawalMarkSuccess,
    WithdrawalOut,
)
from app.services import withdrawal_service

router = APIRouter()


@router.post("/withdrawals", response_model=WithdrawalOut, status_code=201)
def create_withdrawal(payload: WithdrawalCreate, db: Session = Depends(get_db)):
    return withdrawal_service.create_withdrawal(
        db, user_id=payload.user_id, amount=payload.amount
    )


@router.post("/withdrawals/{withdrawal_id}/mark-success", response_model=WithdrawalOut)
def mark_success(
    withdrawal_id: int,
    payload: WithdrawalMarkSuccess,
    db: Session = Depends(get_db),
):
    return withdrawal_service.mark_success(db, withdrawal_id, payload.reference)


@router.post("/withdrawals/{withdrawal_id}/mark-failed", response_model=WithdrawalOut)
def mark_failed(
    withdrawal_id: int,
    payload: WithdrawalMarkFailed,
    db: Session = Depends(get_db),
):
    return withdrawal_service.mark_failed(
        db,
        withdrawal_id,
        status=WithdrawalStatus(payload.status),
        reason=payload.reason,
    )
