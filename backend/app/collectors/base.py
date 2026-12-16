"""
Abstract base class for all collector adapters.
Defines the interface that all vendor collectors must implement.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from app.schemas import NormalizedAsset, NormalizedEvent, NormalizedMetric, SummaryPayload

logger = logging.getLogger(__name__)


class BaseCollector(ABC):
    """Abstract base class for vendor data collectors."""

    def __init__(self, name: str):
        """Initialize collector with name."""
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")

    @abstractmethod
    async def healthcheck(self) -> bool:
        """Check if collector can reach vendor API."""
        pass

    @abstractmethod
    async def fetch_summary(self) -> SummaryPayload:
        """Fetch summary statistics from vendor API."""
        pass

    @abstractmethod
    async def fetch_assets(self) -> List[NormalizedAsset]:
        """Fetch all assets from vendor API."""
        pass

    @abstractmethod
    async def fetch_events(self, since: Optional[datetime] = None) -> List[NormalizedEvent]:
        """Fetch events/alerts from vendor API since timestamp."""
        pass

    @abstractmethod
    async def fetch_metrics(self) -> List[NormalizedMetric]:
        """Fetch metrics/measurements from vendor API."""
        pass
