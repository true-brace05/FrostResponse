from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings

settings = Settings()

engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True,
)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

Base = declarative_base()


#getter for the engine
def get_engine() -> AsyncEngine:
    return engine


# Getter for session factory
def get_session():
    return AsyncSessionLocal()


# Context manager for sessions
async def get_session_context():
    async with AsyncSessionLocal() as session:
        yield session


# Database health check
async def check_database_health() -> bool:
    """Check actual PostgreSQL connectivity."""
    try:
        async with AsyncSessionLocal() as session:
            from sqlalchemy import text
            result = await session.execute(text("SELECT 1"))
            result.fetchone()
        return True
    except Exception:
        return False


# Event listeners for connection monitoring
@event.listens_for(engine.sync_engine, "connect")
def set_timezone(dbapi_connection, connection_record):
    """Set timezone on new connections."""
    cursor = dbapi_connection.cursor()
    cursor.execute("SET timezone = 'UTC'")
    cursor.close()