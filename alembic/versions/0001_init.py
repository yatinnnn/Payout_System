"""init schema

Revision ID: 0001
Revises:
Create Date: 2026-07-18
"""
from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("display_name", sa.String(128)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    sale_status = sa.Enum(
    "pending",
    "approved",
    "rejected",
    name="sale_status",
    create_type=False,
    )

    op.create_table(
        "sales",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("brand", sa.String(64), nullable=False),
        sa.Column("earning", sa.BigInteger, nullable=False),
        sa.Column("status", sale_status, nullable=False, server_default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("reconciled_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_sales_user_status", "sales", ["user_id", "status"])
    op.create_index("ix_sales_status", "sales", ["status"])

    op.create_table(
        "advance_payouts",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("sale_id", sa.Integer, sa.ForeignKey("sales.id"), nullable=False),
        sa.Column("user_id", sa.String(64), sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("amount", sa.BigInteger, nullable=False),
        sa.Column("batch_id", sa.String(64)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint("sale_id", name="uq_advance_sale"),
    )

    wstat = sa.Enum(
    "pending",
    "success",
    "failed",
    "cancelled",
    "rejected",
    name="withdrawal_status",
    create_type=False,
    )

    op.create_table(
        "withdrawals",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("amount", sa.BigInteger, nullable=False),
        sa.Column("status", wstat, nullable=False, server_default="pending"),
        sa.Column("reference", sa.String(128)),
        sa.Column("failure_reason", sa.String(256)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_withdrawals_user_created", "withdrawals", ["user_id", "created_at"])

    lkind = sa.Enum(
    "advance_credit",
    "sale_settlement",
    "advance_debit_on_reject",
    "withdrawal_hold",
    "withdrawal_refund",
    name="ledger_kind",
    create_type=False,
    )

    op.create_table(
        "wallet_ledger",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(64), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("amount", sa.BigInteger, nullable=False),
        sa.Column("kind", lkind, nullable=False),
        sa.Column("ref_type", sa.String(32), nullable=False),
        sa.Column("ref_id", sa.BigInteger, nullable=False),
        sa.Column("note", sa.String(256)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_ledger_user", "wallet_ledger", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_ledger_user", table_name="wallet_ledger")
    op.drop_table("wallet_ledger")
    sa.Enum(name="ledger_kind").drop(op.get_bind(), checkfirst=True)

    op.drop_index("ix_withdrawals_user_created", table_name="withdrawals")
    op.drop_table("withdrawals")
    sa.Enum(name="withdrawal_status").drop(op.get_bind(), checkfirst=True)

    op.drop_table("advance_payouts")

    op.drop_index("ix_sales_status", table_name="sales")
    op.drop_index("ix_sales_user_status", table_name="sales")
    op.drop_table("sales")
    sa.Enum(name="sale_status").drop(op.get_bind(), checkfirst=True)

    op.drop_table("users")
