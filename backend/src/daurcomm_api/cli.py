import argparse
import asyncio
import getpass

from sqlalchemy import select

from daurcomm_api.db import get_session_factory
from daurcomm_api.models import Organization, User, UserRole
from daurcomm_api.security import hash_password


async def create_admin(email: str, full_name: str, organization_name: str, password: str) -> None:
    factory = get_session_factory()
    async with factory() as session:
        organization = await session.scalar(
            select(Organization).where(Organization.slug == "daurcomm")
        )
        if organization is None:
            organization = Organization(name=organization_name, slug="daurcomm")
            session.add(organization)
            await session.flush()

        existing = await session.scalar(
            select(User).where(
                User.organization_id == organization.id,
                User.email == email.lower(),
            )
        )
        if existing is not None:
            raise SystemExit("An account with this email already exists.")

        session.add(
            User(
                organization_id=organization.id,
                email=email.lower(),
                full_name=full_name,
                password_hash=hash_password(password),
                role=UserRole.ADMIN,
                is_active=True,
                password_change_required=False,
            )
        )
        await session.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="DaurComm platform administration commands")
    subparsers = parser.add_subparsers(dest="command", required=True)
    admin_parser = subparsers.add_parser("create-admin", help="Create the first organisation admin")
    admin_parser.add_argument("--email", required=True)
    admin_parser.add_argument("--name", required=True)
    admin_parser.add_argument("--organization", default="DaurComm")

    args = parser.parse_args()
    password = getpass.getpass("Set administrator password (12+ characters): ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")
    if len(password) < 12:
        raise SystemExit("Password must contain at least 12 characters.")

    asyncio.run(
        create_admin(
            args.email.strip().lower(),
            args.name.strip(),
            args.organization,
            password,
        )
    )
    print("Administrator created. Sign in through the platform login page.")


if __name__ == "__main__":
    main()
