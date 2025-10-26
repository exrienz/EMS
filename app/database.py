from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import inspect
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class for models
Base = declarative_base()


from contextlib import asynccontextmanager

@asynccontextmanager
async def get_db_session():
    """Context manager for getting async database sessions."""
    session = async_session_maker()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_db() -> AsyncSession:
    """Dependency for getting async database sessions."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=10)
)
async def init_db():
    """Initialize database tables if they don't exist."""
    try:
        logger.info("Initializing database...")

        # Import models to register them with Base
        from app.models import user, project, product, component, evidence  # noqa: F401

        async with engine.begin() as conn:
            # Check if tables exist
            def check_tables(connection):
                inspector = inspect(connection)
                return inspector.get_table_names()

            existing_tables = await conn.run_sync(check_tables)

            if not existing_tables:
                logger.info("Creating database tables...")
                await conn.run_sync(Base.metadata.create_all)
                logger.info("Database tables created successfully")
            else:
                logger.info(f"Database already initialized with tables: {existing_tables}")

        logger.info("Database initialization complete")
    except Exception as e:
        # Log the error but don't raise if it's just a duplicate table issue
        error_msg = str(e).lower()
        if "duplicate" in error_msg or "already exists" in error_msg or "unique violation" in error_msg:
            logger.info("Database already initialized by another worker")
        else:
            logger.error(f"Failed to initialize database: {e}")
            raise


async def close_db():
    """Close database connections."""
    await engine.dispose()
