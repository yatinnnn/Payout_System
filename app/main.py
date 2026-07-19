from fastapi import FastAPI

from app.api.routes import admin, advance_payouts, sales, users, withdrawals
from app.core.exceptions import register_exception_handlers

app = FastAPI(
    title="User Payout Management System",
    description="Affiliate payout backend — advance payouts, reconciliation, withdrawals.",
    version="1.0.0",
)

register_exception_handlers(app)

app.include_router(users.router, prefix="/api/v1", tags=["users"])
app.include_router(sales.router, prefix="/api/v1", tags=["sales"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["admin"])
app.include_router(advance_payouts.router, prefix="/api/v1", tags=["advance-payouts"])
app.include_router(withdrawals.router, prefix="/api/v1", tags=["withdrawals"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
