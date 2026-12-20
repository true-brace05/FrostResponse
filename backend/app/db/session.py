"""SQLAlchemy 2.x session management for FrostResponse."""

from __future__ import annotations

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Base
from app.db.models.farmer import Farmer
from app.db.models.field import Field
from app.db.models.field_season import FieldSeason
from app.db.models.weather_record import WeatherRecord
from app.db.models.risk_rule import RiskRule
from app.db.models.risk_assessment import RiskAssessment
from app.db.models.knowledge_document import KnowledgeDocument
from app.db.models.knowledge_chunk import KnowledgeChunk
from app.db.models.assessment_evidence import AssessmentEvidence
from app.db.models.action_plan import ActionPlan
from app.db.models.action_item import ActionItem
from app.db.models.farmer_feedback import FarmerFeedback
from app.db.models.notification import Notification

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


def get_session_context():
    """Get async session context for dependency injection."""
    return AsyncSessionLocal


def get_async_session():
    """FastAPI dependency that provides an async session."""
    return AsyncSessionLocal()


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