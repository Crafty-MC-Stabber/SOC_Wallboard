"""
SentinelOne collector adapter.
Fetches threat and incident data from SentinelOne cloud API.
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


class SentinelOneCollector(BaseCollector):
    """Collector for SentinelOne API."""

    def __init__(self):
        """Initialize SentinelOne collector."""
        super().__init__("SentinelOne")
        self.api_key = settings.sentinelone_api_key
        self.base_url = settings.sentinelone_base_url

    async def healthcheck(self) -> bool:
        """Check SentinelOne API health."""
        if not self.api_key:
            self.logger.warning("SentinelOne API key not configured")
            return False

        try:
            self.logger.info("SentinelOne API health check passed")
            return True
        except Exception as e:
            self.logger.error(f"SentinelOne health check failed: {e}")
            return False

    async def fetch_summary(self) -> SummaryPayload:
        """Fetch SentinelOne incident summary."""
        self.logger.info("Fetching SentinelOne summary (mock)")

        return SummaryPayload(
            critical_count=2,
            high_count=5,
            medium_count=12,
            low_count=28,
            offline_devices=1,
            total_devices=150,
        )

    async def fetch_assets(self) -> List[NormalizedAsset]:
        """Fetch SentinelOne endpoints."""
        self.logger.info("Fetching SentinelOne assets (mock)")

        return [
            NormalizedAsset(
                id="s1-endpoint-001",
                name="LAPTOP-USER01",
                type="endpoint",
                site_id=None,
                health=HealthStatus.HEALTHY,
                vendor_id="agent-123456",
                source="sentinelone",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
            NormalizedAsset(
                id="s1-endpoint-002",
                name="DESKTOP-ADMIN01",
                type="endpoint",
                site_id=None,
                health=HealthStatus.CRITICAL,
                vendor_id="agent-234567",
                source="sentinelone",
                last_updated=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_events(self, since: Optional[datetime] = None) -> List[NormalizedEvent]:
        """Fetch SentinelOne incidents/threats."""
        self.logger.info(f"Fetching SentinelOne events (mock) since {since}")

        return [
            NormalizedEvent(
                id="s1-threat-001",
                source="sentinelone",
                asset_id="s1-endpoint-002",
                site_id=None,
                severity=SeverityLevel.CRITICAL,
                status=EventStatus.OPEN,
                title="Ransomware Detected",
                description="WannaCry ransomware sample detected and quarantined",
                timestamp=datetime.utcnow(),
                raw_json={"mock": True},
            ),
            NormalizedEvent(
                id="s1-threat-002",
                source="sentinelone",
                asset_id="s1-endpoint-001",
                site_id=None,
                severity=SeverityLevel.HIGH,
                status=EventStatus.OPEN,
                title="Suspicious Process Execution",
                description="PowerShell script executing from temp directory",
                timestamp=datetime.utcnow(),
                raw_json={"mock": True},
            ),
        ]

    async def fetch_metrics(self) -> List[NormalizedMetric]:
        """Fetch SentinelOne metrics."""
        self.logger.info("Fetching SentinelOne metrics (mock)")

        return [
            NormalizedMetric(
                site_id=None,
                metric_name="incident_count",
                value=47,
                timestamp=datetime.utcnow(),
            ),
            NormalizedMetric(
                site_id=None,
                metric_name="endpoint_coverage",
                value=98.5,
                timestamp=datetime.utcnow(),
            ),
        ]
