"""SQLAlchemy 2.x domain models for FrostResponse Phase 2.

This module replaces the previous session.py with full model definitions.
Do not use Base.metadata.create_all() - use Alembic migrations instead.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UUID,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

# Import all model modules so their tables are registered with Base
from app.db.models.farmer import Farmer  # noqa: F401, F403
from app.db.models.field import Field  # noqa: F401, F403
from app.db.models.field_season import FieldSeason  # noqa: F401, F403
from app.db.models.weather_record import WeatherRecord  # noqa: F401, F403
from app.db.models.risk_rule import RiskRule  # noqa: F401, F403
from app.db.models.risk_assessment import RiskAssessment  # noqa: F401, F403
from app.db.models.knowledge_document import KnowledgeDocument  # noqa: F401, F403
from app.db.models.knowledge_chunk import KnowledgeChunk  # noqa: F401, F403
from app.db.models.assessment_evidence import AssessmentEvidence  # noqa: F401, F403
from app.db.models.action_plan import ActionPlan  # noqa: F401, F403
from app.db.models.action_item import ActionItem  # noqa: F401, F403
from app.db.models.farmer_feedback import FarmerFeedback  # noqa: F401, F403
from app.db.models.notification import Notification  # noqa: F401, F403