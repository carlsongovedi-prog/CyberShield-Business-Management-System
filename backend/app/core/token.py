
from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from app.core.config import settings


def create_access_token(
    user_id: UUID,
    organisation_id: UUID
) -> str:
    """
    Create a signed JWT access token for an authenticated
    user operating within a selected organisation.
    """

    now = datetime.now(timezone.utc)

    expires_at = now + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "org": str(organisation_id),
        "iat": now,
        "exp": expires_at,
        "type": "access"
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    return token


def decode_access_token(token: str) -> dict:
    """
    Verify a JWT and return its payload.
    """

    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={
            "require": ["sub", "org", "iat", "exp"]
        }
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type")

    try:
        UUID(payload["sub"])
        UUID(payload["org"])
    except (ValueError, TypeError):
        raise jwt.InvalidTokenError("Invalid user or organisation ID")

    return payload
