from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import LedgerKind, WalletLedger


def get_balance(db: Session, user_id: str) -> int:
    total = db.scalar(
        select(func.coalesce(func.sum(WalletLedger.amount), 0)).where(
            WalletLedger.user_id == user_id
        )
    )
    return int(total or 0)


def post_ledger(
    db: Session,
    *,
    user_id: str,
    amount: int,
    kind: LedgerKind,
    ref_type: str,
    ref_id: int,
    note: str | None = None,
) -> WalletLedger:
    entry = WalletLedger(
        user_id=user_id,
        amount=amount,
        kind=kind,
        ref_type=ref_type,
        ref_id=ref_id,
        note=note,
    )
    db.add(entry)
    db.flush()
    return entry
