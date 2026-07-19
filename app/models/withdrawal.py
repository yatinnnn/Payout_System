import enum
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class WithdrawalStatus(str, enum.Enum):
    pending = "pending"      # requested, funds held
    success = "success"      # gateway confirmed
    failed = "failed"        # gateway failure
    cancelled = "cancelled"  # user or admin cancelled
    rejected = "rejected"    # gateway rejected


TERMINAL_FAILURE_STATUSES = {
    WithdrawalStatus.failed,
    WithdrawalStatus.cancelled,
    WithdrawalStatus.rejected,
}


class Withdrawal(Base):
    __tablename__ = "withdrawals"
    __table_args__ = (
        Index("ix_withdrawals_user_created", "user_id", "created_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False)  # minor units
    status: Mapped[WithdrawalStatus] = mapped_column(
        Enum(WithdrawalStatus, name="withdrawal_status"),
        default=WithdrawalStatus.pending,
        nullable=False,
    )
    reference: Mapped[str | None] = mapped_column(String(128))  # gateway reference
    failure_reason: Mapped[str | None] = mapped_column(String(256))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="withdrawals")  # noqa: F821
