from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr


    password: str = Field(
        min_length=1,
        max_length=128
    )

    organisation_id: UUID | None = None

class OrganisationOption(BaseModel):
    id: UUID
    name: str
    role: str


class LoginResponse(BaseModel):
    access_token: str | None = None
    token_type: str = "bearer"
    requires_organisation_selection: bool = False
    organisations: list[OrganisationOption] = []
