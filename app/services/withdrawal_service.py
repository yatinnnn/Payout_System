"""Withdrawal flow.

State machine:

    pending ──► success
       │
       ├─────► failed     (refunds balance)
       ├─────► cancelled  (refunds balance)
       └─────► rejected   (refunds balance)

Rules:
- One withdrawal per user per 24h (pending or success blocks new requests).
- Amount held from balance on request (ledger row `withdrawal_hold`).
- On terminal failure, `withdrawal_refund` reverses the hold. Idempotent by
  the withdrawal's own status field.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.exceptions import Conflict, DomainError, NotFound, RateLimited
from app.models import LedgerKind, User, Withdrawal, WithdrawalStatus
from app.models.withdrawal import TERMINAL_FAILURE_STATUSES
from app.models.withdrawal import Withdrawal as _W
from app.services.ledger_service import get_balance, post_ledger


def _acquire_user_lock(db: Session, user_id: str) -> None:
    """Row-level lock on the user to serialise concurrent withdrawal requests."""
    db.execute(select(User).where(User.id == user_id).with_for_update())


def _seconds_until_next_allowed(db: Session, user_id: str) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=settings.withdrawal_cooldown_hours)
    last = db.scalar(
        select(_W)
        .where(
            and_(
                _W.user_id == user_id,
                _W.created_at > cutoff,
                _W.status.in_([WithdrawalStatus.pending, WithdrawalStatus.success]),
            )
        )
        .order_by(_W.created_at.desc())
        .limit(1)
    )
    if last is None:
        return 0
    last_created = last.created_at
    if last_created.tzinfo is None:
        last_created = last_created.replace(tzinfo=timezone.utc)
    next_ok = last_created + timedelta(hours=settings.withdrawal_cooldown_hours)
    delta = next_ok - datetime.now(timezone.utc)
    return max(int(delta.total_seconds()), 0)


def create_withdrawal(db: Session, *, user_id: str, amount: int) -> Withdrawal:
    user = db.get(User, user_id)
    if user is None:
        raise NotFound(f"user {user_id} not found")

    _acquire_user_lock(db, user_id)

    retry_after = _seconds_until_next_allowed(db, user_id)
    if retry_after > 0:
        raise RateLimited(
            "only one withdrawal allowed per 24 hours",
            retry_after_seconds=retry_after,
        )

    balance = get_balance(db, user_id)
    if amount > balance:
        raise DomainError(
            "insufficient balance", balance=balance, requested=amount
        )

    w = Withdrawal(user_id=user_id, amount=amount, status=WithdrawalStatus.pending)
    db.add(w)
    db.flush()

    post_ledger(
        db,
        user_id=user_id,
        amount=-amount,
        kind=LedgerKind.withdrawal_hold,
        ref_type="withdrawal",
        ref_id=w.id,
        note="withdrawal requested",
    )
    db.commit()
    db.refresh(w)
    return w


def mark_success(db: Session, withdrawal_id: int, reference: str | None) -> Withdrawal:
    w = db.get(Withdrawal, withdrawal_id, with_for_update=True)
    if w is None:
        raise NotFound(f"withdrawal {withdrawal_id} not found")
    if w.status != WithdrawalStatus.pending:
        raise Conflict("withdrawal is not pending", current_status=w.status.value)
    w.status = WithdrawalStatus.success
    w.reference = reference
    db.commit()
    db.refresh(w)
    return w


def mark_failed(
    db: Session,
    withdrawal_id: int,
    *,
    status: WithdrawalStatus,
    reason: str | None,
) -> Withdrawal:
    if status not in TERMINAL_FAILURE_STATUSES:
        raise DomainError(f"invalid failure status: {status}")

    w = db.get(Withdrawal, withdrawal_id, with_for_update=True)
    if w is None:
        raise NotFound(f"withdrawal {withdrawal_id} not found")
    if w.status != WithdrawalStatus.pending:
        raise Conflict("withdrawal is not pending", current_status=w.status.value)

    w.status = status
    w.failure_reason = reason

    # refund the hold
    post_ledger(
        db,
        user_id=w.user_id,
        amount=+w.amount,
        kind=LedgerKind.withdrawal_refund,
        ref_type="withdrawal",
        ref_id=w.id,
        note=f"refund: {status.value}",
    )
    db.commit()
    db.refresh(w)
    return w
