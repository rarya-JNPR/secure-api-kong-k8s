import os
import time
from typing import Any, Dict

import jwt

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change")
JWT_ISSUER = os.getenv("JWT_ISSUER", "ai-native")
JWT_ALG = os.getenv("JWT_ALG", "HS256")
JWT_EXP_SECONDS = int(os.getenv("JWT_EXP_SECONDS", "3600"))


def create_access_token(subject: str) -> str:
    now = int(time.time())
    payload: Dict[str, Any] = {
        "sub": subject,
        "iss": JWT_ISSUER,
        "iat": now,
        "exp": now + JWT_EXP_SECONDS,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)


def verify_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG], issuer=JWT_ISSUER)
