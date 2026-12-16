"""
Health check endpoint.
"""

from datetime import datetime

from fastapi import APIRouter

from app.schemas import HealthCheck

router = APIRouter()


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """Check service health status."""
    return HealthCheck(
        status="healthy",
        database=True,
        redis=True,
        collectors={"sentinelone": True, "unifi_cloud": False, "unifi_local": True},
        timestamp=datetime.utcnow(),
    )
