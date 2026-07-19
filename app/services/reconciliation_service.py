"""Reconciliation: admin marks pending sales approved / rejected."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import Conflict, NotFound
from app.models import LedgerKind, Sale, SaleStatus
from app.schemas import ReconcileItem, ReconcileResult
from app.services.ledger_service import post_ledger


def _settle_approved(db: Session, sale: Sale) -> None:
    advance_paid = sale.advance.amount if sale.advance else 0
    remaining = sale.earning - advance_paid
    if remaining != 0:
        post_ledger(
            db,
            user_id=sale.user_id,
            amount=+remaining,
            kind=LedgerKind.sale_settlement,
            ref_type="sale",
            ref_id=sale.id,
            note=f"approved: earning {sale.earning} - advance {advance_paid}",
        )


def _settle_rejected(db: Session, sale: Sale) -> None:
    advance_paid = sale.advance.amount if sale.advance else 0
    if advance_paid > 0:
        post_ledger(
            db,
            user_id=sale.user_id,
            amount=-advance_paid,
            kind=LedgerKind.advance_debit_on_reject,
            ref_type="sale",
            ref_id=sale.id,
            note=f"rejected: reverse advance {advance_paid}",
        )


def reconcile_one(db: Session, item: ReconcileItem) -> ReconcileResult:
    try:
        with db.begin_nested():
            sale = db.get(Sale, item.sale_id, with_for_update=True)
            if sale is None:
                raise NotFound(f"sale {item.sale_id} not found")
            if sale.status != SaleStatus.pending:
                raise Conflict(
                    f"sale {item.sale_id} already reconciled",
                    current_status=sale.status.value,
                )

            if item.decision == "approved":
                sale.status = SaleStatus.approved
                _settle_approved(db, sale)
            else:
                sale.status = SaleStatus.rejected
                _settle_rejected(db, sale)

            sale.reconciled_at = datetime.now(timezone.utc)
        return ReconcileResult(sale_id=item.sale_id, ok=True)
    except (NotFound, Conflict) as e:
        return ReconcileResult(sale_id=item.sale_id, ok=False, error=e.message)


def reconcile_bulk(db: Session, items: list[ReconcileItem]) -> list[ReconcileResult]:
    results = [reconcile_one(db, it) for it in items]
    db.commit()
    return results
