# app/auth.py
import hashlib
import hmac
import os
from typing import Annotated

from fastapi import Depends, Request

COOKIE_JETON = "access_token"
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "true").lower() == "true"


def get_token(request: Request) -> str | None:
    return request.cookies.get(COOKIE_JETON)


def csrf_token_for(access_token: str) -> str:
    return hmac.new(
        access_token.encode("utf-8"),
        b"gearshare:dashboard:close:v1",
        hashlib.sha256,
    ).hexdigest()


def is_valid_csrf_token(
    access_token: str,
    submitted_token: str | None,
) -> bool:
    return submitted_token is not None and hmac.compare_digest(
        csrf_token_for(access_token),
        submitted_token,
    )


Token = Annotated[str | None, Depends(get_token)]