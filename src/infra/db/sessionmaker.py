from contextlib import asynccontextmanager
import os

from sqlalchemy.ext.asyncio.session import AsyncSession, async_sessionmaker


from collections.abc import AsyncGenerator
import asyncio

from sqlalchemy.orm import DeclarativeBase

from sqlalchemy.ext.asyncio import create_async_engine

DB_URL = str(os.getenv("POSTGRES_URL"))

engine = create_async_engine(DB_URL)
async_session: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await asyncio.shield(session.close())


class Base(DeclarativeBase):
    """Base class for the database models."""
