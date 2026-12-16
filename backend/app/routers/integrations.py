"""
Integration endpoints.
"""

from fastapi import APIRouter

from app.collectors.sentinelone import SentinelOneCollector
from app.collectors.unifi_cloud import UniFiCloudCollector
from app.collectors.unifi_local import UniFiLocalCollector

router = APIRouter()


@router.get("/integrations")
async def get_integrations():
    """List active integrations and their status."""
    collectors = [
        SentinelOneCollector(),
        UniFiCloudCollector(),
        UniFiLocalCollector(),
    ]

    integrations = []
    for collector in collectors:
        health = await collector.healthcheck()
        integrations.append(
            {
                "name": collector.name,
                "healthy": health,
                "last_check": "2024-12-16T12:00:00Z",
            }
        )

    return {"integrations": integrations}
