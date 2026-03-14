import asyncio
import time

from sqlalchemy.exc import OperationalError

from app.database import Base, engine
from app import models  # noqa: F401  # ensures models are imported


async def main() -> None:
    max_attempts = 30
    delay_seconds = 1

    for attempt in range(1, max_attempts + 1):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            print("[create_tables] Tables created successfully.")
            break
        except (OperationalError, OSError, ConnectionError) as exc:
            print(f"[create_tables] Database not ready (attempt {attempt}/{max_attempts}): {exc}")
            if attempt == max_attempts:
                print("[create_tables] Giving up, database still not reachable.")
                raise
            await asyncio.sleep(delay_seconds)


if __name__ == "__main__":
    asyncio.run(main())

