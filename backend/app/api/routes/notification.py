"""Notification API routes with CRUD and pagination."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import  List, Optional
import uuid

from app.db.session import get_async_session
from app.db.models import Notification
from app.api.schemas.notification import NotificationCreate, NotificationUpdate, NotificationSchema

router = APIRouter(tags=["notifications"], prefix="/notifications")


@router.get(
    "/",
    summary="List notifications with pagination",
    response_model=List[NotificationSchema],
)
async def list_notifications(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    farmer_id: Optional[uuid.UUID] = Query(
        None, description="Filter by farmer ID"
    ),
    channel: Optional[str] = Query(
        None, max_length=30, description="Filter by channel"
    ),
    delivery_status: Optional[str] = Query(
        None, max_length=30, description="Filter by delivery status"
    ),
    db: AsyncSession = Depends(get_async_session),
):
    """List notifications with pagination and optional filtering."""
    query = select(Notification)

    if farmer_id is not None:
        query = query.where(Notification.farmer_id == farmer_id)
    if channel is not None:
        query = query.where(Notification.channel == channel)
    if delivery_status is not None:
        query = query.where(Notification.delivery_status == delivery_status)

    query = query.order_by(Notification.scheduled_at.desc())

    offset = (page - 1) * size
    query = query.offset(offset).limit(size)

    result = await db.execute(query)
    notifications = result.scalars().all()
    return notifications


@router.post(
    "/",
    summary="Create a new notification",
    response_model=NotificationSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_notification(
    notif_in: NotificationCreate,
    db: AsyncSession = Depends(get_async_session),
):
    """Create a new notification."""
    notification = Notification(
        farmer_id=notif_in.farmer_id,
        field_id=notif_in.field_id,
        action_plan_id=notif_in.action_plan_id,
        channel=notif_in.channel,
        message=notif_in.message,
        scheduled_at=notif_in.scheduled_at,
        delivery_status=notif_in.delivery_status,
    )
    db.add(notification)
    await db.commit()
    await db.refresh(notification)
    return notification


@router.get(
    "/{notif_id}",
    summary="Get notification by ID",
    response_model=NotificationSchema,
)
async def get_notification(
    notif_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_session),
):
    """Get a specific notification by ID."""
    result = await db.execute(
        select(Notification).where(Notification.id == notif_id)
    )
    notification = result.scalar_one_or_none()
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found",
        )
    return notification