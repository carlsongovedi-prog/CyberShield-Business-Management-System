from app.core.dependencies import get_current_context
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.orm import get_db_session
from app.schemas.auth import LoginRequest, LoginResponse
from app.services.auth_service import authenticate_user
from app.core.token import create_access_token
from app.models.organisation import Organisation


router = APIRouter()

@router.post(
    "/login",
    response_model=LoginResponse
)
def login(
    request: LoginRequest,
    db: Session = Depends(get_db_session)
):
    # step 1: Verify employee credentials.
    result = authenticate_user(
        db,
        request.email,
        request.password
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    user, memberships = result

    # Step 2: Check whether an organisation was selected.
    if request.organisation_id is not None:

        selected_membership = next(
            (
                membership
                for membership in memberships
                if membership.organisation_id == request.organisation_id
            ),
            None
        )

        if selected_membership is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid organisation selection"
            )
    # Step 3: If multiple organisations exist, request selection.
    elif len(memberships) > 1:

        organisations = []

        for membership in memberships:
            organisation = db.get(
                Organisation,
                membership.organisation_id
            )

            if organisation is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Organisation is unavailable"
                )

            organisations.append({
                "id": organisation.id,
                "name": organisation.name,
                "role": membership.role
            })

        return LoginResponse(
            requires_organisation_selection=True,
            organisations=organisations
        )

    # Step 4: Automatically select the only organisation.
    else:
        selected_membership = memberships[0]


    # Step 5: Generate an organisation-aware access token.
    access_token = create_access_token(
        user_id=user.id,
        organisation_id=selected_membership.organisation_id
    )

    return LoginResponse(
        access_token=access_token,
        requires_organisation_selection=False
    )

@router.get("/me")
def get_my_profile(
    context: dict = Depends(get_current_context)
):
    user = context["user"]
    organisation = context["organisation"]
    membership = context["membership"]

    return {
        "user_id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "organisation": organisation.name,
        "role": membership.role
    }
