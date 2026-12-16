"""
Wallboard data endpoints.
"""

from datetime import datetime

from fastapi import APIRouter

from app.collectors.sentinelone import SentinelOneCollector
from app.collectors.unifi_cloud import UniFiCloudCollector
from app.collectors.unifi_local import UniFiLocalCollector
from app.schemas import WallboardSummary

router = APIRouter()


@router.get("/summary", response_model=WallboardSummary)
async def get_wallboard_summary():
    """Get wallboard summary statistics."""
    s1 = SentinelOneCollector()
    unifi_cloud = UniFiCloudCollector()
    unifi_local = UniFiLocalCollector()

    s1_summary = await s1.fetch_summary()
    unifi_cloud_summary = await unifi_cloud.fetch_summary()
    unifi_local_summary = await unifi_local.fetch_summary()

    return WallboardSummary(
        critical_incidents=s1_summary.critical_count + unifi_cloud_summary.critical_count,
        high_incidents=s1_summary.high_count + unifi_cloud_summary.high_count,
        offline_devices=(
            unifi_cloud_summary.offline_devices + unifi_local_summary.offline_devices
        ),
        failed_sites=0,
        total_events_today=47,
        last_updated=datetime.utcnow(),
    )


@router.get("/sites")
async def get_wallboard_sites():
    """Get site health data."""
    return {
        "sites": [
            {
                "id": "site-01",
                "name": "Main Office",
                "health": "healthy",
                "device_count": 45,
                "critical_issues": 0,
                "last_updated": "2024-12-16T12:00:00Z",
            },
            {
                "id": "default",
                "name": "Local Network",
                "health": "critical",
                "device_count": 28,
                "critical_issues": 1,
                "last_updated": "2024-12-16T12:00:00Z",
            },
        ]
    }


@router.get("/events")
async def get_wallboard_events(limit: int = 50, severity: str = None):
    """Get recent events."""
    s1 = SentinelOneCollector()
    unifi_cloud = UniFiCloudCollector()
    unifi_local = UniFiLocalCollector()

    s1_events = await s1.fetch_events()
    unifi_cloud_events = await unifi_cloud.fetch_events()
    unifi_local_events = await unifi_local.fetch_events()

    all_events = s1_events + unifi_cloud_events + unifi_local_events
    all_events.sort(key=lambda x: x.timestamp, reverse=True)

    return {"events": all_events[:limit], "total": len(all_events)}


@router.get("/assets/attention")
async def get_assets_needing_attention():
    """Get assets requiring attention."""
    s1 = SentinelOneCollector()
    unifi_cloud = UniFiCloudCollector()
    unifi_local = UniFiLocalCollector()

    s1_assets = await s1.fetch_assets()
    unifi_cloud_assets = await unifi_cloud.fetch_assets()
    unifi_local_assets = await unifi_local.fetch_assets()

    critical_assets = [
        a
        for a in s1_assets + unifi_cloud_assets + unifi_local_assets
        if a.health.value in ["critical", "offline"]
    ]

    return {"assets": critical_assets}
