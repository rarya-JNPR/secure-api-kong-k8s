from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel

from .auth import create_access_token, verify_token
from .db import init_db, list_users, verify_user

app = FastAPI(title="User Service", version="1.0.0")


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class VerifyResponse(BaseModel):
    valid: bool
    subject: Optional[str] = None


@app.on_event("startup")
def startup() -> None:
    init_db()


def _get_bearer_token(authorization: Optional[str]) -> Optional[str]:
    if not authorization:
        return None
    parts = authorization.split()
    if len(parts) == 2 and parts[0].lower() == "bearer":
        return parts[1]
    return None


def require_jwt(authorization: Optional[str] = Header(None)) -> dict:
    token = _get_bearer_token(authorization)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing token")
    try:
        return verify_token(token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/login", response_model=TokenResponse)
def login(body: LoginRequest) -> TokenResponse:
    if not verify_user(body.username, body.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(body.username)
    return TokenResponse(access_token=token)


@app.get("/verify", response_model=VerifyResponse)
def verify(authorization: Optional[str] = Header(None)) -> VerifyResponse:
    token = _get_bearer_token(authorization)
    if not token:
        return VerifyResponse(valid=False)
    try:
        payload = verify_token(token)
        return VerifyResponse(valid=True, subject=payload.get("sub"))
    except Exception:
        return VerifyResponse(valid=False)


@app.get("/users")
def users(_: dict = Depends(require_jwt)) -> dict:
    return {"users": list_users()}
