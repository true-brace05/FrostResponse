"""AssessmentEvidence service module - database operations for AssessmentEvidence domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import  List, Optional
import uuid

from app.db.models import AssessmentEvidence
from app.api.schemas.assessment_evidence import AssessmentEvidenceCreate, AssessmentEvidenceUpdate, AssessmentEvidenceSchema


async def create_assessment_evidence(
    db: AsyncSession, evidence_in: AssessmentEvidenceCreate
) -> AssessmentEvidence:
    """Create a new assessment evidence record."""
    db_evidence = AssessmentEvidence(
        field_season_id=evidence_in.field_season_id,
        risk_rule_id=evidence_in.risk_rule_id,
        evidence_type=evidence_in.evidence_type,
        source=evidence_in.source,
        recorded_at=evidence_in.recorded_at,
        data_summary=evidence_in.data_summary,
        storage_key=evidence_in.storage_key,
    )
    db.add(db_evidence)
    await db.commit()
    await db.refresh(db_evidence)
    return db_evidence


async def get_assessment_evidence(
    db: AsyncSession, evidence_id: uuid.UUID
) -> Optional[AssessmentEvidence]:
    """Get assessment evidence by ID."""
    result = await db.execute(
        select(AssessmentEvidence).where(AssessmentEvidence.id == evidence_id)
    )
    return result.scalar_one_or_none()


async def list_assessment_evidence(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    field_season_id: Optional[uuid.UUID] = None,
    risk_rule_id: Optional[uuid.UUID] = None,
    evidence_type: Optional[str] = None,
) -> List[AssessmentEvidence]:
    """List assessment evidence with pagination and filtering."""
    query = select(AssessmentEvidence)
    if field_season_id is not None:
        query = query.where(AssessmentEvidence.field_season_id == field_season_id)
    if risk_rule_id is not None:
        query = query.where(AssessmentEvidence.risk_rule_id == risk_rule_id)
    if evidence_type is not None:
        query = query.where(AssessmentEvidence.evidence_type == evidence_type)
    query = query.order_by(AssessmentEvidence.recorded_at.desc())
    offset = (page - 1) * size
    query = query.offset(offset).limit(size)
    result = await db.execute(query)
    return result.scalars().all()


async def update_assessment_evidence(
    db: AsyncSession,
    evidence_id: uuid.UUID,
    evidence_in: AssessmentEvidenceUpdate,
) -> Optional[AssessmentEvidence]:
    """Update assessment evidence."""
    result = await db.execute(
        select(AssessmentEvidence).where(AssessmentEvidence.id == evidence_id)
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        return None
    update_data = evidence_in.model_dump(exclude_unset=True)
    for evidence_attr, value in update_data.items():
        setattr(evidence, evidence_attr, value)
    await db.commit()
    await db.refresh(evidence)
    return evidence


async def delete_assessment_evidence(
    db: AsyncSession, evidence_id: uuid.UUID
) -> bool:
    """Delete assessment evidence."""
    result = await db.execute(
        select(AssessmentEvidence).where(AssessmentEvidence.id == evidence_id)
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        return False
    await db.delete(evidence)
    await db.commit()
    return True