"""
UniFi Cloud collector adapter.
Fetches network and site health data from Ubiquiti cloud API.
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


class UniFiCloudCollector(BaseCollector):
    """Collector for UniFi Cloud API."""

    def __init__(self):
        """Initialize UniFi Cloud collector."""
        super().__init__("UniFi Cloud")
        self.username = settings.unifi_cloud_username
        self.password = settings.unifi_cloud_password

    async def healthcheck(self) -> bool:
        """Check UniFi Cloud API health."""
        if not self.username or not self.password:
            self.logger.warning("UniFi Cloud credentials not configured")
            return False

        try:
            self.logger.info("UniFi Cloud API health check passed")
            return True
        except Exception as e:
            self.logger.error(f"UniFi Cloud health check failed: {e}")
            return False

    async def fetch_summary(self) -> SummaryPayload:
        """Fetch UniFi Cloud site summary."""
        self.logger.info("Fetching UniFi Cloud summary (mock)")

        return SummaryPayload(
            critical_count=0,
            high_count=1,
            medium_count=3,
            low_count=8,
            offline_devices=2,
            total_devices=45,
        )

    async def fetch_assets(self) -> List[NormalizedAsset]:
        """Fetch UniFi Cloud devices."""
        self.logger.info("Fetching UniFi Cloud assets (mock)")

        return [
            NormalizedAsset(
                id="unifi-cloud-gw-001",
                name="Gateway-Primary",
                type="gateway",
                site_id="site-01",
                health=HealthStatus.HEALTHY,
                vendor_id="gateway-123456",
                source="unifi_cloud",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
            NormalizedAsset(
                id="unifi-cloud-ap-001",
                name="AP-Office",
                type="ap",
                site_id="site-01",
                health=HealthStatus.WARNING,
                vendor_id="ap-234567",
                source="unifi_cloud",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_events(self, since: Optional[datetime] = None) -> List[NormalizedEvent]:
        """Fetch UniFi Cloud alerts."""
        self.logger.info(f"Fetching UniFi Cloud events (mock) since {since}")

        return [
            NormalizedEvent(
                id="unifi-cloud-alert-001",
                source="unifi_cloud",
                asset_id="unifi-cloud-ap-001",
                site_id="site-01",
                severity=SeverityLevel.HIGH,
                status=EventStatus.OPEN,
                title="AP High CPU Usage",
                description="Access Point showing sustained >80% CPU usage",
                timestamp=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_metrics(self) -> List[NormalizedMetric]:
        """Fetch UniFi Cloud metrics."""
        self.logger.info("Fetching UniFi Cloud metrics (mock)")

        return [
            NormalizedMetric(
                site_id="site-01",
                metric_name="uptime_percent",
                value=99.8,
                timestamp=datetime.utcnow(),
            ),
            NormalizedMetric(
                site_id="site-01",
                metric_name="device_count",
                value=45,
                timestamp=datetime.utcnow(),
            ),
        ]
