"""
Pydantic schemas for request/response validation.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class SeverityLevel(str, Enum):
    """Normalized severity levels."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class EventStatus(str, Enum):
    """Normalized event status."""

    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"


class HealthStatus(str, Enum):
    """Normalized health status."""

    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


class NormalizedSite(BaseModel):
    """Normalized site/location entity."""

    id: str
    name: str
    source: str
    health: HealthStatus
    location: Optional[str] = None
    device_count: int = 0

    class Config:
        from_attributes = True


class NormalizedAsset(BaseModel):
    """Normalized asset (endpoint, gateway, switch, AP, client)."""

    id: str
    name: str
    type: str
    site_id: Optional[str] = None
    health: HealthStatus
    vendor_id: str
    source: str
    raw_json: Optional[dict] = None
    last_updated: datetime

    class Config:
        from_attributes = True


class NormalizedEvent(BaseModel):
    """Normalized event (threat, outage, alert)."""

    id: str
    source: str
    asset_id: Optional[str] = None
    site_id: Optional[str] = None
    severity: SeverityLevel
    status: EventStatus
    title: str
    description: str
    timestamp: datetime
    raw_json: Optional[dict] = None

    class Config:
        from_attributes = True


class NormalizedMetric(BaseModel):
    """Normalized metric (time-series data)."""

    asset_id: Optional[str] = None
    site_id: Optional[str] = None
    metric_name: str
    value: float
    timestamp: datetime

    class Config:
        from_attributes = True


class SummaryPayload(BaseModel):
    """Summary data returned by a collector."""

    critical_count: int = 0
    high_count: int = 0
    medium_count: int = 0
    low_count: int = 0
    offline_devices: int = 0
    total_devices: int = 0

    class Config:
        from_attributes = True


class WallboardSummary(BaseModel):
    """Wallboard summary statistics."""

    critical_incidents: int
    high_incidents: int
    offline_devices: int
    failed_sites: int
    total_events_today: int
    last_updated: datetime


class HealthCheck(BaseModel):
    """Service health status."""

    status: str
    database: bool
    redis: bool
    collectors: dict[str, bool]
    timestamp: datetime
