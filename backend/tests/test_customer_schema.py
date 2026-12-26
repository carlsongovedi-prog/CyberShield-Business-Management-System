import pytest
from datetime import datetime, timezone
from uuid import uuid4

from pydantic import ValidationError

from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate
)


def test_valid_customer_creation():
    customer = CustomerCreate(
        full_name="John Doe",
        email="john@example.com",
        phone="+256700123456",
        company_name="Example Ltd"
    )

    assert customer.full_name == "John Doe"
    assert customer.email == "john@example.com"
    assert customer.status == "Lead"


def test_customer_creation_without_optional_fields():
    customer = CustomerCreate(
        full_name="Jane Doe",
        email="jane@example.com"
    )

    assert customer.phone is None
    assert customer.company_name is None


def test_invalid_customer_email_is_rejected():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Doe",
            email="invalid-email"
        )


def test_customer_name_too_short_is_rejected():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="J",
            email="john@example.com"
        )


def test_customer_response_from_database_attributes():
    customer_id = uuid4()
    now = datetime.now(timezone.utc)

    database_record = type("CustomerRecord", (), {
        "id": customer_id,
        "full_name": "John Doe",
        "email": "john@example.com",
        "phone": None,
        "company_name": "Example Ltd",
        "status": "Lead",
        "created_at": now,
        "updated_at": now
    })()

    response = CustomerResponse.model_validate(database_record)

    assert response.id == customer_id
    assert response.full_name == "John Doe"
    assert response.status == "Lead"

def test_invalid_customer_status_is_rejected():
    with pytest.raises(ValidationError):
        CustomerCreate(
            full_name="John Doe",
            email="john@example.com",
            status="Pending"
        )

def test_customer_update_accepts_valid_status():
    customer = CustomerUpdate(
        status="Active"
    )

    assert customer.status == "Active"



def test_customer_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        CustomerUpdate(
            status="Pending"
        )
