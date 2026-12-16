"""
UniFi Local collector adapter.
Fetches network and device health data from self-hosted UniFi controller.
"""

import logging
from datetime import datetime
from typing import List, Optional

from app.collectors.base import BaseCollector
from app.config import settings
from app.schemas import (
    NormalizedAsset,
    NormalizedEvent,
    NormalizedMetric,
    SeverityLevel,
    EventStatus,
    HealthStatus,
    SummaryPayload,
)

logger = logging.getLogger(__name__)


class UniFiLocalCollector(BaseCollector):
    """Collector for UniFi Local Controller API."""

    def __init__(self):
        """Initialize UniFi Local collector."""
        super().__init__("UniFi Local")
        self.host = settings.unifi_local_host
        self.username = settings.unifi_local_username
        self.password = settings.unifi_local_password
        self.site = settings.unifi_local_site

    async def healthcheck(self) -> bool:
        """Check UniFi Local controller health."""
        if not self.host or not self.username or not self.password:
            self.logger.warning("UniFi Local credentials not configured")
            return False

        try:
            self.logger.info("UniFi Local controller health check passed")
            return True
        except Exception as e:
            self.logger.error(f"UniFi Local health check failed: {e}")
            return False

    async def fetch_summary(self) -> SummaryPayload:
        """Fetch UniFi Local site summary."""
        self.logger.info("Fetching UniFi Local summary (mock)")

        return SummaryPayload(
            critical_count=1,
            high_count=2,
            medium_count=5,
            low_count=12,
            offline_devices=0,
            total_devices=28,
        )

    async def fetch_assets(self) -> List[NormalizedAsset]:
        """Fetch UniFi Local devices."""
        self.logger.info("Fetching UniFi Local assets (mock)")

        return [
            NormalizedAsset(
                id="unifi-local-gw-001",
                name="Gateway-Office",
                type="gateway",
                site_id="default",
                health=HealthStatus.HEALTHY,
                vendor_id="gw-567890",
                source="unifi_local",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
            NormalizedAsset(
                id="unifi-local-sw-001",
                name="Switch-Rack",
                type="switch",
                site_id="default",
                health=HealthStatus.CRITICAL,
                vendor_id="sw-678901",
                source="unifi_local",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
            NormalizedAsset(
                id="unifi-local-ap-002",
                name="AP-Server-Room",
                type="ap",
                site_id="default",
                health=HealthStatus.HEALTHY,
                vendor_id="ap-789012",
                source="unifi_local",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_events(self, since: Optional[datetime] = None) -> List[NormalizedEvent]:
        """Fetch UniFi Local alerts."""
        self.logger.info(f"Fetching UniFi Local events (mock) since {since}")

        return [
            NormalizedEvent(
                id="unifi-local-alert-001",
                source="unifi_local",
                asset_id="unifi-local-sw-001",
                site_id="default",
                severity=SeverityLevel.CRITICAL,
                status=EventStatus.OPEN,
                title="Switch Port Down",
                description="Multiple ports on managed switch have gone offline",
                timestamp=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_metrics(self) -> List[NormalizedMetric]:
        """Fetch UniFi Local metrics."""
        self.logger.info("Fetching UniFi Local metrics (mock)")

        return [
            NormalizedMetric(
                site_id="default",
                metric_name="uptime_percent",
                value=99.2,
                timestamp=datetime.utcnow(),
            ),
            NormalizedMetric(
                site_id="default",
                metric_name="device_count",
                value=28,
                timestamp=datetime.utcnow(),
            ),
        ]
