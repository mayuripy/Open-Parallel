import socket
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker

from src.app.settings import get_settings

settings = get_settings()

DATABASE_URL = settings.database_url
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+asyncpg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

engine = create_async_engine(DATABASE_URL, echo=False, future=True)


def _mask_database_url(url: str) -> str:
    try:
        parsed = make_url(url)
        return parsed.render_as_string(hide_password=True)
    except Exception:
        return "<invalid DATABASE_URL>"


def _validate_database_url(url: str) -> None:
    if not url:
        raise RuntimeError(
            "Database configuration is missing. Set SUPABASE_* variables or DATABASE_URL."
        )

    try:
        parsed = make_url(url)
    except Exception as exc:
        raise RuntimeError(
            "Invalid DATABASE_URL format. Expected a SQLAlchemy URL like "
            "'postgresql+asyncpg://user:pass@host:5432/dbname'."
        ) from exc

    if not parsed.host:
        raise RuntimeError(
            f"Invalid database URL (missing host): {_mask_database_url(url)}"
        )

    try:
        socket.getaddrinfo(parsed.host, parsed.port or 5432)
    except socket.gaierror as exc:
        raise RuntimeError(
            f"Database host '{parsed.host}' could not be resolved. "
            "Check SUPABASE_DB_HOST/DATABASE_URL."
        ) from exc


async def validate_database_startup() -> None:
    _validate_database_url(DATABASE_URL)

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        raise RuntimeError(
            "Database connectivity check failed during startup. "
            f"URL: {_mask_database_url(DATABASE_URL)}"
        ) from exc

async def get_session() -> AsyncSession:
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        yield session
