from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

CustomerStatus = Literal[
    "Lead",
    "Prospect",
    "Active",
    "Inactive"
]

class CustomerCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=255
    )

    email: EmailStr

    phone: str | None = Field(
        default=None,
        max_length=30
    )

    company_name: str | None = Field(
        default=None,
        max_length=255
    )

    status: CustomerStatus = "Lead"


class CustomerResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: EmailStr
    phone: str | None
    company_name: str | None
    status: str
    created_at: datetime
    updated_at: datetime
class CustomerUpdate(BaseModel):

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=255
    )

    email: EmailStr | None = None

    phone: str | None = Field(
        default=None,
        max_length=30
    )

    company_name: str | None = Field(
        default=None,
        max_length=255
    )

    status: CustomerStatus | None = None
