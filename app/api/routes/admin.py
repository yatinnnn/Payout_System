from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.database import get_db
from app.schemas import ReconcileRequest, ReconcileResponse
from app.services.reconciliation_service import reconcile_bulk

router = APIRouter(dependencies=[Depends(require_admin)])


@router.post("/reconcile", response_model=ReconcileResponse)
def reconcile(payload: ReconcileRequest, db: Session = Depends(get_db)) -> ReconcileResponse:
    results = reconcile_bulk(db, payload.items)
    return ReconcileResponse(results=results)
