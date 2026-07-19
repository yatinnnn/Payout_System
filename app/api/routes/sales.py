from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFound
from app.database import get_db
from app.models import Sale, SaleStatus, User
from app.schemas import SaleCreate, SaleOut

router = APIRouter()


@router.post("/sales", response_model=SaleOut, status_code=201)
def create_sale(payload: SaleCreate, db: Session = Depends(get_db)) -> Sale:
    if db.get(User, payload.user_id) is None:
        raise NotFound(f"user {payload.user_id} not found")
    s = Sale(
        user_id=payload.user_id,
        brand=payload.brand,
        earning=payload.earning,
        status=SaleStatus.pending,
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@router.get("/sales", response_model=list[SaleOut])
def list_sales(
    db: Session = Depends(get_db),
    user_id: str | None = Query(default=None),
    status: SaleStatus | None = Query(default=None),
):
    stmt = select(Sale)
    if user_id:
        stmt = stmt.where(Sale.user_id == user_id)
    if status:
        stmt = stmt.where(Sale.status == status)
    return db.scalars(stmt.order_by(Sale.id.desc())).all()
