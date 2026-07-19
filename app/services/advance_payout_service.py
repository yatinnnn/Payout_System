"""Advance payout job.

Selects eligible pending sales that do NOT yet have an advance-payout row and
posts a 10% advance to the user's wallet ledger. UNIQUE(sale_id) on
`advance_payouts` is the ultimate idempotency guard; the pre-check + row lock
avoids doing wasted work under normal conditions.
"""
from __future__ import annotations

import uuid

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.models import AdvancePayout, LedgerKind, Sale, SaleStatus
from app.services.ledger_service import post_ledger


def _advance_amount(earning: int) -> int:
    # basis points: 1000 bps = 10%
    return (earning * settings.advance_rate_bps) // 10_000


def run_advance_payout_job(db: Session) -> tuple[str, int, int]:
    """Idempotent: safe to call any number of times."""
    batch_id = uuid.uuid4().hex[:12]

    # eligible = pending sales with no existing advance row
    subq = select(AdvancePayout.sale_id)
    eligible_ids = list(
        db.scalars(
            select(Sale.id)
            .where(Sale.status == SaleStatus.pending)
            .where(Sale.id.notin_(subq))
            .order_by(Sale.id)
        )
    )

    processed = 0
    total = 0

    for sale_id in eligible_ids:
        # per-sale transaction so a single failure doesn't poison the batch
        try:
            with db.begin_nested():
                sale = db.get(Sale, sale_id, with_for_update=True)
                if sale is None or sale.status != SaleStatus.pending:
                    continue
                # re-check: another worker may have inserted between our scan and lock
                exists = db.scalar(
                    select(AdvancePayout.id).where(AdvancePayout.sale_id == sale.id)
                )
                if exists:
                    continue

                amount = _advance_amount(sale.earning)
                if amount <= 0:
                    continue

                db.add(
                    AdvancePayout(
                        sale_id=sale.id,
                        user_id=sale.user_id,
                        amount=amount,
                        batch_id=batch_id,
                    )
                )
                post_ledger(
                    db,
                    user_id=sale.user_id,
                    amount=+amount,
                    kind=LedgerKind.advance_credit,
                    ref_type="sale",
                    ref_id=sale.id,
                    note=f"advance 10% of {sale.earning}",
                )
                processed += 1
                total += amount
        except IntegrityError:
            # UNIQUE(sale_id) tripped by a concurrent worker — safe to skip
            db.rollback()
            continue

    db.commit()
    return batch_id, processed, total
