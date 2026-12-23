from fastapi import Cookie, Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel
from src.config.settings import SESSION_COOKIE_NAME
from src.middleware.auth_deps import get_current_session, require_permission
from src.services.session_service import SessionService


class MemoryRedis:
    def __init__(self):
        self._data = {}

    def setex(self, k, ttl, v):
        self._data[k] = v

    def get(self, k):
        return self._data.get(k)

    def delete(self, k):
        self._data.pop(k, None)


app = FastAPI(title="rbac-session-module")
app.state.session_service = SessionService(MemoryRedis())


class LoginRequest(BaseModel):
    email: str
    password: str


@app.post("/login")
def login(body: LoginRequest, response: Response):
    if body.email == "admin@example.com" and body.password == "secret":
        roles = ["admin"]
    elif body.email == "viewer@example.com" and body.password == "secret":
        roles = ["viewer"]
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    sid = app.state.session_service.create(body.email, roles)
    response.set_cookie(SESSION_COOKIE_NAME, sid, httponly=True, samesite="lax", secure=False)
    return {"status": "logged_in", "roles": roles}


@app.post("/rotate")
def rotate(response: Response, sid: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME)):
    new_sid = app.state.session_service.rotate(sid or "")
    if not new_sid:
        raise HTTPException(status_code=401, detail="Invalid session")
    response.set_cookie(SESSION_COOKIE_NAME, new_sid, httponly=True, samesite="lax", secure=False)
    return {"status": "rotated"}


@app.post("/logout")
def logout(response: Response, sid: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME)):
    app.state.session_service.revoke(sid)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return {"status": "logged_out"}


@app.get("/me")
def me(session: dict = Depends(get_current_session)):
    return session


@app.get("/reports")
def read_reports(session: dict = Depends(require_permission("reports:read"))):
    return {"reports": ["q4-audit"], "user": session["uid"]}


@app.delete("/users/{user_id}")
def delete_user(user_id: str, session: dict = Depends(require_permission("users:delete"))):
    return {"deleted": user_id, "by": session["uid"]}

