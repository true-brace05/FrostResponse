"""Notification service module - database operations for Notification domain."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import  List, Optional
import uuid

from app.db.models import Notification
from app.api.schemas.notification import NotificationCreate, NotificationUpdate, NotificationSchema


async def create_notification(
    db: AsyncSession, notif_in: NotificationCreate
) -> Notification:
    """Create a new notification."""
    db_notif = Notification(
        farmer_id=notif_in.farmer_id,
        field_id=notif_in.field_id,
        action_plan_id=notif_in.action_plan_id,
        channel=notif_in.channel,
        message=notif_in.message,
        scheduled_at=notif_in.scheduled_at,
        delivery_status=notif_in.delivery_status,
    )
    db.add(db_notif)
    await db.commit()
    await db.refresh(db_notif)
    return db_notif


async def get_notification(
    db: AsyncSession, notif_id: uuid.UUID
) -> Optional[Notification]:
    """Get a notification by ID."""
    result = await db.execute(
        select(Notification).where(Notification.id == notif_id)
    )
    return result.scalar_one_or_none()


async def list_notifications(
    db: AsyncSession,
    page: int = 1,
    size: int = 20,
    farmer_id: Optional[uuid.UUID] = None,
    channel: Optional[str] = None,
    delivery_status: Optional[str] = None,
) -> List[Notification]:
    """List notifications with pagination and filtering."""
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
    return result.scalars().all()


async def update_notification(
    db: AsyncSession,
    notif_id: uuid.UUID,
    notif_in: NotificationUpdate,
) -> Optional[Notification]:
    """Update a notification."""
    result = await db.execute(
        select(Notification).where(Notification.id == notif_id)
    )
    notif = result.scalar_one_or_none()
    if not notif:
        return None
    update_data = notif_in.model_dump(exclude_unset=True)
    for notif_attr, value in update_data.items():
        setattr(notif, notif_attr, value)
    await db.commit()
    await db.refresh(notif)
    return notif


async def delete_notification(
    db: AsyncSession, notif_id: uuid.UUID
) -> bool:
    """Delete a notification."""
    result = await db.execute(
        select(Notification).where(Notification.id == notif_id)
    )
    notif = result.scalar_one_or_none()
    if not notif:
        return False
    await db.delete(notif)
    await db.commit()
    return True