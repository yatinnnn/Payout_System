from fastapi import Header

from app.config import settings
from app.core.exceptions import Unauthorized


def require_admin(x_admin_key: str | None = Header(default=None)) -> None:
    """Placeholder admin guard. Replace with JWT/RBAC in production."""
    if x_admin_key != settings.admin_api_key:
        raise Unauthorized("Admin API key required", header="X-Admin-Key")
