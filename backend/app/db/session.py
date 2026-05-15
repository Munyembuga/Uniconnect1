from collections.abc import AsyncGenerator
import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import DEFAULT_SQLITE_URL, get_settings


settings = get_settings()
database_url = settings.database_url

try:
    engine = create_async_engine(database_url, pool_pre_ping=True)
except ModuleNotFoundError as exc:
    if "asyncpg" in str(exc) and database_url.startswith("postgresql+asyncpg"):
        logging.getLogger(__name__).warning(
            "asyncpg is not installed; falling back to SQLite for local startup"
        )
        engine = create_async_engine(DEFAULT_SQLITE_URL, pool_pre_ping=True)
    else:
        raise

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
