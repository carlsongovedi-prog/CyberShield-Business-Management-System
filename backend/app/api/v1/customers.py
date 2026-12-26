from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from uuid import UUID
from fastapi import HTTPException, status
from datetime import datetime, timezone
from fastapi import Response


from app.db.orm import get_db_session
from app.core.dependencies import require_permission
from app.models.customer import Customer
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate,
)


router = APIRouter()

@router.get(
    "/",
    response_model=list[CustomerResponse]
)
def list_customers(
    db: Session = Depends(get_db_session),
    context: dict = Depends(
        require_permission("customers:read")
    )
):
    organisation_id = context["organisation"].id

    statement = select(Customer).where(
        Customer.organisation_id == organisation_id,
        Customer.deleted_at.is_(None)
    )

    customers = db.execute(
        statement
    ).scalars().all()

    return customers
@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=201
)
def create_customer(
    request: CustomerCreate,
    db: Session = Depends(get_db_session),
    context: dict = Depends(
        require_permission("customers:create")
    )
):
    customer = Customer(
        organisation_id=context["organisation"].id,
        **request.model_dump()
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer

@router.get(
    "/{customer_id}",
    response_model=CustomerResponse
)
def get_customer(
    customer_id: UUID,
    db: Session = Depends(get_db_session),
    context: dict = Depends(
        require_permission("customers:read")
    )
):
    organisation_id = context["organisation"].id

    statement = select(Customer).where(
        Customer.id == customer_id,
        Customer.organisation_id == organisation_id,
        Customer.deleted_at.is_(None)
    )

    customer = db.execute(
        statement
    ).scalar_one_or_none()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer

@router.patch(
    "/{customer_id}",
    response_model=CustomerResponse
)
def update_customer(
    customer_id: UUID,
    request: CustomerUpdate,
    db: Session = Depends(get_db_session),
    context: dict = Depends(
        require_permission("customers:update")
    )
):
    organisation_id = context["organisation"].id

    statement = select(Customer).where(
        Customer.id == customer_id,
        Customer.organisation_id == organisation_id,
        Customer.deleted_at.is_(None)
    )

    customer = db.execute(
        statement
    ).scalar_one_or_none()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    changes = request.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update fields provided"
        )
    if any(
        changes.get(field) is None
        for field in ("full_name", "email")
        if field in changes
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Full name and email cannot be null"
        )

    for field, value in changes.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)

    return customer
@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_customer(
    customer_id: UUID,
    db: Session = Depends(get_db_session),
    context: dict = Depends(
        require_permission("customers:delete")
    )
):
    organisation_id = context["organisation"].id

    statement = select(Customer).where(
        Customer.id == customer_id,
        Customer.organisation_id == organisation_id,
        Customer.deleted_at.is_(None)
    )

    customer = db.execute(
        statement
    ).scalar_one_or_none()

    if customer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    customer.deleted_at = datetime.now(timezone.utc)

    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
