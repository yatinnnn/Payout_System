from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.database import get_db
from app.schemas import AdvanceRunResponse
from app.services.advance_payout_service import run_advance_payout_job

router = APIRouter()


@router.post(
    "/advance-payouts/run",
    response_model=AdvanceRunResponse,
    dependencies=[Depends(require_admin)],
)
def run_advance(db: Session = Depends(get_db)) -> AdvanceRunResponse:
    batch_id, count, total = run_advance_payout_job(db)
    return AdvanceRunResponse(
        batch_id=batch_id, sales_processed=count, total_advance_paid=total
    )
