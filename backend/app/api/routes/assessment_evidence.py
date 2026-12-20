"""AssessmentEvidence API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import AssessmentEvidence
from app.api.schemas.assessment_evidence import AssessmentEvidenceCreate, AssessmentEvidenceUpdate, AssessmentEvidenceSchema

router = APIRouter(tags=["assessment_evidence"], prefix="/assessment_evidence")


@router.get(
    "/",
    summary="List assessment evidence with pagination",
    response_model=List[AssessmentEvidenceSchema],
)
async def list_assessment_evidence(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    field_season_id: Optional[uuid.UUID] = Query(
        None, description="Filter by field season ID"
    ),
    risk_rule_id: Optional[uuid.UUID] = Query(
        None, description="Filter by risk rule ID"
    ),
    evidence_type: Optional[str] = Query(
        None, max_length=50, description="Filter by evidence type"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List assessment evidence with pagination and optional filtering."""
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
    evidences = result.scalars().all()
    return evidences


@router.post(
    "/",
    summary="Create a new assessment evidence record",
    response_model=AssessmentEvidenceSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_assessment_evidence(
    evidence_in: AssessmentEvidenceCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new assessment evidence record."""
    evidence = AssessmentEvidence(
        field_season_id=evidence_in.field_season_id,
        risk_rule_id=evidence_in.risk_rule_id,
        evidence_type=evidence_in.evidence_type,
        source=evidence_in.source,
        recorded_at=evidence_in.recorded_at,
        data_summary=evidence_in.data_summary,
        storage_key=evidence_in.storage_key,
    )
    db.add(evidence)
    await db.commit()
    await db.refresh(evidence)
    return evidence


@router.get(
    "/{evidence_id}",
    summary="Get assessment evidence by ID",
    response_model=AssessmentEvidenceSchema,
)
async def get_assessment_evidence(
    evidence_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific assessment evidence by ID."""
    result = await db.execute(
        select(AssessmentEvidence).where(AssessmentEvidence.id == evidence_id)
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment evidence not found",
        )
    return evidence