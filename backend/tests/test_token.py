
import jwt
import pytest

from uuid import uuid4

from app.core.config import settings
from app.core.token import create_access_token, decode_access_token


def test_access_token_creation():
    user_id = uuid4()
    organisation_id = uuid4()

    token = create_access_token(user_id, organisation_id)

    assert isinstance(token, str)
    assert len(token) > 0


def test_access_token_decoding():
    user_id = uuid4()
    organisation_id = uuid4()

    token = create_access_token(user_id, organisation_id)
    payload = decode_access_token(token)

    assert payload["sub"] == str(user_id)
    assert payload["org"] == str(organisation_id)
    assert payload["type"] == "access"
    assert "exp" in payload


def test_invalid_signature_is_rejected():
    user_id = uuid4()
    organisation_id = uuid4()

    token = jwt.encode(
        {
            "sub": str(user_id),
            "org": str(organisation_id),
            "iat": 1900000000,
            "exp": 1900001800,
            "type": "access"
        },
        "incorrect-test-secret-that-is-long-enough",
        algorithm=settings.JWT_ALGORITHM
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)


def test_tampered_token_is_rejected():
    user_id = uuid4()
    organisation_id = uuid4()

    token = create_access_token(user_id, organisation_id)

    parts = token.split(".")
    parts[1] = parts[1][:-1] + (
        "A" if parts[1][-1] != "A" else "B"
    )

    tampered_token = ".".join(parts)

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(tampered_token)


def test_token_without_organisation_is_rejected():
    user_id = uuid4()

    token = jwt.encode(
        {
            "sub": str(user_id),
            "iat": 1900000000,
            "exp": 1900001800,
            "type": "access"
        },
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(token)
