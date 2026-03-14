import asyncio
import os

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal
from app.models.user import User
from app.auth.security import get_password_hash


def _get_env(name: str, default: str) -> str:
    value = os.getenv(name, default)
    return value.strip() or default


ADMIN_USERNAME = _get_env("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = _get_env("ADMIN_PASSWORD", "Admin123!")
ADMIN_EMAIL = _get_env("ADMIN_EMAIL", "admin@example.com")
ADMIN_NOM = _get_env("ADMIN_NOM", "Administrateur MEDD")


async def seed_admin() -> None:
    async with AsyncSessionLocal() as session:  # type: AsyncSession
        # Vérifier si un admin existe déjà
        result = await session.execute(select(User).where(User.username == ADMIN_USERNAME))
        existing = result.scalar_one_or_none()
        if existing:
            print(f"[seed_admin] User '{ADMIN_USERNAME}' already exists, skipping.")
            return

        admin = User(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            password=get_password_hash(ADMIN_PASSWORD),
            nom=ADMIN_NOM,
            role="admin",
            is_active=True,
        )
        session.add(admin)
        await session.commit()
        print(f"[seed_admin] Created default admin user '{ADMIN_USERNAME}' with password '{ADMIN_PASSWORD}'.")


if __name__ == "__main__":
    asyncio.run(seed_admin())

