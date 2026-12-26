from unittest.mock import MagicMock
from uuid import uuid4
from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.db.orm import get_db_session
from app.core.dependencies import get_current_context

client = TestClient(app)

@pytest.fixture
def organisation_id():
    return uuid4()


@pytest.fixture
def mock_context(organisation_id):
    return {
        "user":MagicMock(),
        "organisation": MagicMock(id=organisation_id),
        "membership": MagicMock(role="Owner"),
        "role": "Owner"
    }

@pytest.fixture
def mock_db():
    return MagicMock()

@pytest.fixture
def test_client(mock_db,mock_context):
    def override_database():
        yield mock_db

    def override_authentication():
        return mock_context

    app.dependency_overrides[get_db_session] = override_database
    app.dependency_overrides[get_current_context] = override_authentication

    yield client

    app.dependency_overrides.clear()

def test_list_customers(test_client, mock_db, organisation_id):
    customer = MagicMock()
    customer.id = uuid4()
    customer.full_name = "Test Customer"
    customer.email = "customer@example.com"
    customer.phone = None
    customer.company_name = "Test Company"
    customer.status = "Lead"
    customer.created_at = MagicMock()
    customer.updated_at = MagicMock()

    mock_db.execute.return_value.scalars.return_value.all.return_value = [
        customer
    ]

    response = test_client.get("/api/v1/customers/")


    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["full_name"] == "Test Customer"
    assert response.json()[0]["email"] == "customer@example.com"

def test_create_customer(
    test_client,
    mock_db,
    organisation_id
):
    def populate_database_defaults(customer):
        customer.id = uuid4()
        customer.created_at = datetime.now(timezone.utc)
        customer.updated_at = datetime.now(timezone.utc)

    mock_db.refresh.side_effect = populate_database_defaults

    response = test_client.post(
        "/api/v1/customers/",
        json={
            "full_name": "Jane Doe",
            "email": "jane@example.com",
            "phone": "0700000000",
            "company_name": "Example Ltd",
            "status": "Lead"
        }
    )

    assert response.status_code == 201
    assert response.json()["full_name"] == "Jane Doe"
    assert response.json()["email"] == "jane@example.com"

    mock_db.add.assert_called_once()

    created_customer = mock_db.add.call_args[0][0]

    assert created_customer.organisation_id == organisation_id
    assert created_customer.full_name == "Jane Doe"

def test_get_customer(
    test_client,
    mock_db
):
    customer = MagicMock()
    customer.id = uuid4()
    customer.full_name = "Jane Doe"
    customer.email = "jane@example.com"
    customer.phone = "0700000000"
    customer.company_name = "Example Ltd"
    customer.status = "Lead"
    customer.created_at = datetime.now(timezone.utc)
    customer.updated_at = datetime.now(timezone.utc)


    mock_db.execute.return_value.scalar_one_or_none.return_value = customer

    response = test_client.get(
        f"/api/v1/customers/{customer.id}"
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Jane Doe"
    assert response.json()["email"] == "jane@example.com"
def test_update_customer(
    test_client,
    mock_db
):
    customer = MagicMock()
    customer.id = uuid4()
    customer.full_name = "Jane Doe"
    customer.email = "jane@example.com"
    customer.phone = "0700000000"
    customer.company_name = "Example Ltd"
    customer.status = "Lead"
    customer.created_at = datetime.now(timezone.utc)
    customer.updated_at = datetime.now(timezone.utc)

    mock_db.execute.return_value.scalar_one_or_none.return_value = customer

    response = test_client.patch(
        f"/api/v1/customers/{customer.id}",
        json={
            "full_name": "Jane Smith",
            "status": "Active"
        }
    )

    assert response.status_code == 200
    assert response.json()["full_name"] == "Jane Smith"
    assert response.json()["status"] == "Active"
    assert customer.full_name == "Jane Smith"
    assert customer.status == "Active"

    mock_db.commit.assert_called_once()


def test_delete_customer(
    test_client,
    mock_db
):
    customer = MagicMock()
    customer.id = uuid4()
    customer.deleted_at = None

    mock_db.execute.return_value.scalar_one_or_none.return_value = customer

    response = test_client.delete(
        f"/api/v1/customers/{customer.id}"
    )

    assert response.status_code == 204
    assert customer.deleted_at is not None
    mock_db.commit.assert_called_once()

def test_get_missing_customer(
    test_client,
    mock_db
):
    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    customer_id = uuid4()

    response = test_client.get(
        f"/api/v1/customers/{customer_id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"

def test_staff_cannot_update_customer(
    test_client,
    mock_context
):
    mock_context["role"] = "Staff"

    response = test_client.patch(
        f"/api/v1/customers/{uuid4()}",
        json={
            "full_name": "Updated Name"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "You do not have permission to perform this action"
    )


def test_customer_from_another_organisation_not_accessible(
    test_client,
    mock_db
):
    customer_id = uuid4()

    # Simulate a customer query that finds no record
    # within the authenticated organisation.
    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    response = test_client.get(
        f"/api/v1/customers/{customer_id}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Customer not found"
def test_get_customer_query_is_organisation_scoped(
    test_client,
    mock_db,
    organisation_id
):
    customer_id = uuid4()

    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    response = test_client.get(
        f"/api/v1/customers/{customer_id}"
    )

    assert response.status_code == 404

    statement = mock_db.execute.call_args[0][0]

    compiled_query = str(statement.compile())

    assert "customers.organisation_id" in compiled_query
    assert organisation_id in statement.compile().params.values()

def test_list_customers_query_is_organisation_scoped(
    test_client,
    mock_db,
    organisation_id
):
    mock_db.execute.return_value.scalars.return_value.all.return_value = []

    response = test_client.get("/api/v1/customers/")

    assert response.status_code == 200
    assert response.json() == []

    statement = mock_db.execute.call_args[0][0]

    compiled_query = str(statement.compile())

    assert "customers.organisation_id" in compiled_query
    assert organisation_id in statement.compile().params.values()


def test_update_customer_query_is_organisation_scoped(
    test_client,
    mock_db,
    organisation_id
):
    customer_id = uuid4()

    mock_db.execute.return_value.scalar_one_or_none.return_value = None

    response = test_client.patch(
        f"/api/v1/customers/{customer_id}",
        json={"full_name": "Updated Customer"}
    )

    assert response.status_code == 404

    statement = mock_db.execute.call_args[0][0]

    compiled_query = str(statement.compile())

    assert "customers.organisation_id" in compiled_query
    assert organisation_id in statement.compile().params.values()


def test_delete_customer_query_is_organisation_scoped(
    test_client,
    mock_db,
    organisation_id
):
    customer_id = uuid4()

    mock_db.execute.return_value.scalar_one_or_none.return_value = None


    response = test_client.delete(
        f"/api/v1/customers/{customer_id}"
    )

    assert response.status_code == 404

    statement = mock_db.execute.call_args[0][0]

    compiled_query = str(statement.compile())

    assert "customers.organisation_id" in compiled_query
    assert organisation_id in statement.compile().params.values()
