from unittest.mock import MagicMock, patch

from app.services.auth_service import authenticate_user


def test_authenticate_user_with_valid_credentials():
    db = MagicMock()

    user = MagicMock()
    user.id = "user-123"
    user.password_hash = "hashed-password"
    user.is_active = True

    membership = MagicMock()
    membership.status = "Active"

    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=user)),
        MagicMock(scalars=MagicMock(
            return_value=MagicMock(all=MagicMock(
                return_value=[membership]
            ))
        ))
    ]

    with patch(
        "app.services.auth_service.verify_password",
        return_value=True
    ):
        result = authenticate_user(
            db,
            "test@cybershield.ug",
            "CorrectPassword123"
        )

    assert result is not None
    assert result[0] is user
    assert result[1] == [membership]


def test_authenticate_user_rejects_wrong_password():
    db = MagicMock()

    user = MagicMock()
    user.password_hash = "hashed-password"

    db.execute.return_value.scalar_one_or_none.return_value = user

    with patch(
        "app.services.auth_service.verify_password",
        return_value=False
    ):
        result = authenticate_user(
            db,
            "test@cybershield.ug",
            "WrongPassword"
        )

    assert result is None


def test_authenticate_user_rejects_inactive_user():
    db = MagicMock()

    user = MagicMock()
    user.password_hash = "hashed-password"
    user.is_active = False

    db.execute.return_value.scalar_one_or_none.return_value = user

    with patch(
        "app.services.auth_service.verify_password",
        return_value=True
    ):
        result = authenticate_user(
            db,
            "test@cybershield.ug",
            "CorrectPassword123"
        )

    assert result is None


def test_authenticate_user_rejects_user_without_active_membership():
    db = MagicMock()

    user = MagicMock()
    user.password_hash = "hashed-password"
    user.is_active = True

    db.execute.side_effect = [
        MagicMock(scalar_one_or_none=MagicMock(return_value=user)),
        MagicMock(scalars=MagicMock(
            return_value=MagicMock(all=MagicMock(return_value=[]))
        ))
    ]

    with patch(
        "app.services.auth_service.verify_password",
        return_value=True
    ):
        result = authenticate_user(
            db,
            "test@cybershield.ug",
            "CorrectPassword123"
        )

    assert result is None
