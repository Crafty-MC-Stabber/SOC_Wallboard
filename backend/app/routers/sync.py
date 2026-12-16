"""
Manual sync endpoints.
"""

from fastapi import APIRouter
from app.sync_orchestrator import SyncOrchestrator

router = APIRouter()


@router.post("/all")
async def trigger_manual_sync():
    """Manually trigger sync of all collectors."""
    orchestrator = SyncOrchestrator()
    results = await orchestrator.sync_all()
    
    return {
        "message": "Sync completed",
        "status": "success",
        "results": results,
    }
