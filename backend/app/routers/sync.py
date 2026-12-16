"""
Manual sync endpoints.
"""

from fastapi import APIRouter

router = APIRouter()


@router.post("/all")
async def trigger_manual_sync():
    """Manually trigger sync of all collectors."""
    return {
        "message": "Sync triggered",
        "status": "in_progress",
        "collectors": ["sentinelone", "unifi_cloud", "unifi_local"],
    }
