import enum
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Enum, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LedgerKind(str, enum.Enum):
    advance_credit = "advance_credit"                 # +10% advance
    sale_settlement = "sale_settlement"               # + (earning - advance) on approval
    advance_debit_on_reject = "advance_debit_on_reject"  # - advance on rejection
    withdrawal_hold = "withdrawal_hold"               # - amount when withdrawal requested
    withdrawal_refund = "withdrawal_refund"           # + amount when withdrawal fails


class WalletLedger(Base):
    """Append-only balance ledger. User balance = SUM(amount) WHERE user_id=?."""

    __tablename__ = "wallet_ledger"
    __table_args__ = (Index("ix_ledger_user", "user_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    amount: Mapped[int] = mapped_column(BigInteger, nullable=False)  # signed, minor units
    kind: Mapped[LedgerKind] = mapped_column(
        Enum(LedgerKind, name="ledger_kind"), nullable=False
    )
    ref_type: Mapped[str] = mapped_column(String(32), nullable=False)  # 'sale' | 'withdrawal'
    ref_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    note: Mapped[str | None] = mapped_column(String(256))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
