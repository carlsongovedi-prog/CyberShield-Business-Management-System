
from unittest.mock import MagicMock, patch
from uuid import uuid4

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.core.dependencies import (
    get_current_context,
    require_permission
)


def make_credentials():
    return HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="valid-test-token"
    )


@patch("app.core.dependencies.decode_access_token")
def test_valid_user_context(mock_decode):
    user_id = uuid4()
    organisation_id = uuid4()

    mock_decode.return_value = {
        "sub": str(user_id),
        "org": str(organisation_id)
    }

    user = MagicMock()
    user.id = user_id
    user.is_active = True

    organisation = MagicMock()
    organisation.id = organisation_id

    membership = MagicMock()
    membership.role = "Owner"

    db = MagicMock()
    db.get.side_effect = [user, organisation]
    db.execute.return_value.scalar_one_or_none.return_value = membership

    result = get_current_context(
        credentials=make_credentials(),
        db=db
    )

    assert result["user"] is user
    assert result["organisation"] is organisation
    assert result["membership"] is membership
    assert result["role"] == "Owner"


def test_missing_token_is_rejected():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        get_current_context(
            credentials=None,
            db=db
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Authentication required"


@patch("app.core.dependencies.decode_access_token")
def test_invalid_token_is_rejected(mock_decode):
    mock_decode.side_effect = jwt.InvalidTokenError("Invalid token")

    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        get_current_context(
            credentials=make_credentials(),
            db=db
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid or expired access token"


@patch("app.core.dependencies.decode_access_token")
def test_inactive_user_is_rejected(mock_decode):
    user_id = uuid4()
    organisation_id = uuid4()

    mock_decode.return_value = {
        "sub": str(user_id),
        "org": str(organisation_id)
    }

    user = MagicMock()
    user.is_active = False

    db = MagicMock()
    db.get.return_value = user

    with pytest.raises(HTTPException) as exc:
        get_current_context(
            credentials=make_credentials(),
            db=db
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "User account is inactive or unavailable"


@patch("app.core.dependencies.decode_access_token")
def test_suspended_membership_is_rejected(mock_decode):
    user_id = uuid4()
    organisation_id = uuid4()

    mock_decode.return_value = {
        "sub": str(user_id),
        "org": str(organisation_id)
    }

    user = MagicMock()
    user.is_active = True

    db = MagicMock()
    db.get.return_value = user
    db.execute.return_value.scalar_one_or_none.return_value = None

    with pytest.raises(HTTPException) as exc:
        get_current_context(
            credentials=make_credentials(),
            db=db
        )

    assert exc.value.status_code == 403
    assert exc.value.detail == "Active organisation membership required"

def test_permission_checker_allows_authorised_role():
    context = {
        "role": "Staff",
        "user": MagicMock(),
        "organisation": MagicMock(),
        "membership": MagicMock()
    }

    checker = require_permission("customers:create")

    result = checker(context=context)

    assert result is context


def test_permission_checker_rejects_unauthorised_role():
    context = {
        "role": "Staff",
        "user": MagicMock(),
        "organisation": MagicMock(),
        "membership": MagicMock()
    }

    checker = require_permission("customers:update")

    with pytest.raises(HTTPException) as exc:
        checker(context=context)

    assert exc.value.status_code == 403
    assert exc.value.detail == (
        "You do not have permission to perform this action"
    )


def test_permission_checker_allows_owner():
    context = {
        "role": "Owner",
        "user": MagicMock(),
        "organisation": MagicMock(),
        "membership": MagicMock()
    }

    checker = require_permission("finance:manage")

    result = checker(context=context)

    assert result is context
