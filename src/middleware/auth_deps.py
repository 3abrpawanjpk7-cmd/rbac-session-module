from typing import Optional
from fastapi import Cookie, Depends, HTTPException, Request, status
from src.config.settings import SESSION_COOKIE_NAME
from src.services.rbac_service import has_permission


def get_current_session(
    request: Request,
    sid: Optional[str] = Cookie(default=None, alias=SESSION_COOKIE_NAME),
) -> dict:
    svc = request.app.state.session_service
    session = svc.validate_and_touch(sid)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
        )
    return session


def require_permission(permission: str):
    def _checker(session: dict = Depends(get_current_session)) -> dict:
        if not has_permission(session.get("roles", []), permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Forbidden",
            )
        return session

    return _checker
