"""
Database initialization and session management.
"""

import logging
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from app.config import settings

logger = logging.getLogger(__name__)

# Base class for all ORM models
Base = declarative_base()

# Engine and session factory
engine = None
async_session_maker = None
AsyncSessionLocal = None


async def init_db():
    """Initialize database engine and create tables."""
    global engine, async_session_maker, AsyncSessionLocal

    # Convert PostgreSQL URL to async driver
    db_url = settings.postgres_url.replace("postgresql://", "postgresql+asyncpg://")

    engine = create_async_engine(
        db_url,
        echo=settings.debug,
        future=True,
    )

    async_session_maker = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )
    
    AsyncSessionLocal = async_session_maker

    logger.info("Database initialized")


async def get_session():
    """Get database session."""
    if AsyncSessionLocal is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    async with AsyncSessionLocal() as session:
        yield session
