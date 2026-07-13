"""Database setup with SQLModel (Pydantic + SQLAlchemy combined)"""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlmodel import SQLModel, Session
from .config import settings
from .utils import get_logger

logger = get_logger(__name__)

# Create async engine
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
)

# Create async session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db():
    """Initialize database - create all tables"""
    logger.info("🔌 Initializing database...")

    # Create all tables from SQLModel models
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    logger.info("✅ Database tables created")


async def close_db():
    """Close database connection"""
    await engine.dispose()
    logger.info("✅ Database connections closed")


async def get_session() -> AsyncSession:
    """Get database session for dependency injection"""
    async with async_session() as session:
        yield session
