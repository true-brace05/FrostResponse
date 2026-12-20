import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session_context, check_database_health

router = APIRouter(tags=["v1"])


@router.get("/health", summary="API health check")
async def api_health():
    """Returns API health status."""
    return {
        "status": "healthy",
        "message": "FrostResponse API is running",
    }


@router.get("/health/database", summary="Database health check")
async def database_health(session=Depends(get_session_context)):
    """Checks actual PostgreSQL connectivity.

    Returns actual database connectivity status.
    Returns False if the database connection fails.
    """
    is_healthy = await check_database_health()
    if not is_healthy:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connectivity check failed",
        )
    return {"status": "healthy", "database": "connected"}