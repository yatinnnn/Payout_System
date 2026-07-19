from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import Conflict, NotFound
from app.database import get_db
from app.models import User, Withdrawal
from app.schemas import BalanceOut, UserCreate, UserOut, WithdrawalOut
from app.services.ledger_service import get_balance

router = APIRouter()


@router.post("/users", response_model=UserOut, status_code=201)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    if db.get(User, payload.id):
        raise Conflict(f"user {payload.id} already exists")
    u = User(id=payload.id, display_name=payload.display_name)
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


@router.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: str, db: Session = Depends(get_db)) -> User:
    u = db.get(User, user_id)
    if u is None:
        raise NotFound(f"user {user_id} not found")
    return u


@router.get("/users/{user_id}/balance", response_model=BalanceOut)
def user_balance(user_id: str, db: Session = Depends(get_db)) -> BalanceOut:
    if db.get(User, user_id) is None:
        raise NotFound(f"user {user_id} not found")
    return BalanceOut(user_id=user_id, balance=get_balance(db, user_id))


@router.get("/users/{user_id}/withdrawals", response_model=list[WithdrawalOut])
def user_withdrawals(user_id: str, db: Session = Depends(get_db)):
    if db.get(User, user_id) is None:
        raise NotFound(f"user {user_id} not found")
    rows = db.scalars(
        select(Withdrawal).where(Withdrawal.user_id == user_id).order_by(Withdrawal.created_at.desc())
    ).all()
    return rows
