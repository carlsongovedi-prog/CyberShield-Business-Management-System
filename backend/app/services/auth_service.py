from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.user import User
from app.models.organisation_membership import OrganisationMembership


def authenticate_user(
    db: Session,
    email: str,
    password: str
):
    """
    Verify user credentials and retrieve active memberships.

    Returns:
        (user, memberships) if authenication succeeds.
        None if authentication fails
    """

    normalised_email = email.strip().lower()

    statement = select(User).where(
        func.lower(User.email) == normalised_email
    )

    user = db.execute(statement).scalar_one_or_none()

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    membership_statement = select(
        OrganisationMembership
    ).where(
        OrganisationMembership.user_id == user.id,
        OrganisationMembership.status == "Active"
    )

    memberships = db.execute(
        membership_statement
    ).scalars().all()

    if not memberships:
        return None


    return user, memberships
