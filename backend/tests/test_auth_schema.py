import pytest
from uuid import uuid4

from pydantic import ValidationError

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    OrganisationOption,
)


def test_valid_login_request():
    request = LoginRequest(
        email="employee@cybershield.ug",
        password="SecurePassword123"
    )

    assert request.email == "employee@cybershield.ug"
    assert request.password == "SecurePassword123"
    assert request.organisation_id is None


def test_login_request_with_organisation():
    organisation_id = uuid4()

    request = LoginRequest(
        email="employee@cybershield.ug",
        password="SecurePassword123",
        organisation_id=organisation_id
    )

    assert request.organisation_id == organisation_id


def test_invalid_email_is_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="not-an-email",
            password="SecurePassword123"
        )


def test_empty_password_is_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="employee@cybershield.ug",
            password=""
        )


def test_login_response_requires_organisation_selection():
    response = LoginResponse(
        requires_organisation_selection=True,
        organisations=[
            OrganisationOption(
                id=uuid4(),
                name="CyberShield Security Solutions",
                role="Owner"
            ),
            OrganisationOption(
                id=uuid4(),
                name="Another Organisation",
                role="Admin"
            )
        ]
    )

    assert response.requires_organisation_selection is True
    assert len(response.organisations) == 2
    assert response.organisations[0].name == "CyberShield Security Solutions"
    assert response.organisations[0].role == "Owner"
    assert response.access_token is None


def test_login_response_with_access_token():
    response = LoginResponse(
        access_token="test-access-token",
        requires_organisation_selection=False
    )

    assert response.access_token == "test-access-token"
    assert response.token_type == "bearer"
    assert response.requires_organisation_selection is False
