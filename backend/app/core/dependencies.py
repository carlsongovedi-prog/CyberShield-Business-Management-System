import jwt

from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session


from app.db.orm import get_db_session
from app.core.permissions import has_permission
from app.core.token import decode_access_token
from app.models.user import User
from app.models.organisation import Organisation
from app.models.organisation_membership import OrganisationMembership


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db_session)
):

    # 1. Check whether a Bearer token was supplied.
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )


    # 2. Validate and decode the token
    try:
        payload = decode_access_token(credentials.credentials)

    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 3. Extract the user and organisation IDs
    user_id = UUID(payload["sub"])
    organisation_id = UUID(payload["org"])

    # 4. Confirm that the user still exists and is active.
    user = db.get(User, user_id)

    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or unavailable",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 5. Confirm that the user still has active membership.
    statement = select(OrganisationMembership).where(
        OrganisationMembership.user_id == user_id,
        OrganisationMembership.organisation_id == organisation_id,
        OrganisationMembership.status == "Active"
    )

    membership = db.execute(statement).scalar_one_or_none()

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Active organisation membership required"
        )

    # 6. Confirm that the organisation exists.
    organisation = db.get(Organisation, organisation_id)

    if organisation is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organisation unavailable"
        )

    # 7. Return the verified authentication context.
    return {
        "user": user,
        "organisation": organisation,
        "membership": membership,
        "role": membership.role
    }

def require_permission(permission: str):

    def permission_checker(
        context: dict = Depends(get_current_context)
    ):
        role = context["role"]

        if not has_permission(role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action"
            )

        return context

    return permission_checker
