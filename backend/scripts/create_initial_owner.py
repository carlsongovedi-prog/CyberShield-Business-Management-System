import getpass
import sys

from sqlalchemy import func, select

from app.core.security import hash_password
from app.db.orm import SessionLocal
from app.models.organisation import Organisation
from app.models.user import User
from app.models.organisation_membership import OrganisationMembership


def create_initial_owner():

    print("\nCyberShield Initial Owner Setup")
    print("--------------------------------")

    full_name = input("Owner full name: ").strip()
    email = input("Owner email: ").strip().lower()

    if not full_name or not email:
        print("Name and email are required.")
        sys.exit(1)

    password = getpass.getpass("Create password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        sys.exit(1)

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        sys.exit(1)

    db = SessionLocal()

    try:
        organisation_count = db.query(Organisation).count()
        user_count = db.query(User).count()
        membership_count = db.query(OrganisationMembership).count()

        if organisation_count or user_count or membership_count:
            print("Bootstrap blocked: database already contains records.")
            print("Initial Owner setup is only permitted on an empty database.")
            return

        organisation = db.execute(
            select(Organisation).where(
                func.lower(Organisation.email)
                == "admin@cybershield.ug"
            )
        ).scalar_one_or_none()

        if organisation is None:
            organisation = Organisation(
                name="CyberShield Security Solutions",
                email="admin@cybershield.ug",
                address="Kampala, Uganda"
            )

            db.add(organisation)
            db.flush()

        owner = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            is_active=True
        )

        db.add(owner)
        db.flush()

        membership = OrganisationMembership(
            user_id=owner.id,
            organisation_id=organisation.id,
            role="Owner",
            status="Active"
        )

        db.add(membership)

        db.commit()

        print("\nInitial Owner account created successfully.")
        print(f"Organisation: {organisation.name}")
        print(f"Owner: {owner.full_name}")
        print(f"Email: {owner.email}")
        print("Role: Owner")

    except Exception:
        db.rollback()
        print("Setup failed. Database changes were rolled back.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_initial_owner()
