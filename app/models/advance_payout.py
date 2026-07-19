from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AdvancePayout(Base):
    """One row per sale that has been paid a 10% advance.

    UNIQUE(sale_id) is the idempotency guarantee: the advance-payout job can run
    any number of times and each sale still receives at most one advance.
    """

    __tablename__ = "advance_payouts"
    __table_args__ = (UniqueConstraint("sale_id", name="uq_advance_sale"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    sale_id: Mapped[int] = mapped_column(ForeignKey("sales.id"), nullable=False)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False)  # minor units
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    batch_id: Mapped[str | None] = mapped_column(String(64))  # optional job run id

    sale: Mapped["Sale"] = relationship(back_populates="advance")  # noqa: F821
