from typing import AsyncGenerator
import asyncio

import asyncpg
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from .config import get_settings


class Base(DeclarativeBase):
    pass


settings = get_settings()


def _ensure_database_exists(database_url: str) -> None:
    """
    Si la base de données de `database_url` n'existe pas, on la crée
    en se connectant à la base d'admin Postgres (`postgres`).
    """
    url = make_url(database_url)
    database_name = url.database
    if not database_name:
        return

    # On se connecte à la base 'postgres' sur le même serveur / user / mot de passe
    admin_url = url.set(database="postgres").set(drivername="postgresql")
    dsn = admin_url.render_as_string(hide_password=False)

    async def _ensure() -> None:
        conn = await asyncpg.connect(dsn=dsn)
        try:
            exists = await conn.fetchval(
                "SELECT 1 FROM pg_database WHERE datname = $1",
                database_name,
            )
            if not exists:
                owner = url.username or "postgres"
                # On quote le nom de la base pour supporter les noms avec majuscules/espaces
                await conn.execute(f'CREATE DATABASE "{database_name}" OWNER {owner}')
        finally:
            await conn.close()

    # On ne doit pas appeler asyncio.run() si une boucle existe déjà
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        asyncio.run(_ensure())
    else:
        # Cas théorique : si on importe ce module alors qu'une boucle tourne déjà
        loop.create_task(_ensure())


_ensure_database_exists(settings.database_url)

engine = create_async_engine(settings.database_url, echo=False, future=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session

