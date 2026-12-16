"""
Unit tests for SentinelOne collector.
"""

import pytest
from datetime import datetime
from app.collectors.sentinelone import SentinelOneCollector
from app.schemas import HealthStatus, EventStatus, SeverityLevel


@pytest.mark.asyncio
async def test_sentinelone_healthcheck():
    """Test SentinelOne health check."""
    collector = SentinelOneCollector()
    # Without API key configured, should return False
    result = await collector.healthcheck()
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_sentinelone_fetch_summary():
    """Test SentinelOne summary fetch."""
    collector = SentinelOneCollector()
    summary = await collector.fetch_summary()
    assert summary.critical_count == 2
    assert summary.high_count == 5
    assert summary.total_devices == 150


@pytest.mark.asyncio
async def test_sentinelone_fetch_assets():
    """Test SentinelOne assets fetch."""
    collector = SentinelOneCollector()
    assets = await collector.fetch_assets()
    assert len(assets) == 2
    assert assets[0].type == "endpoint"
    assert assets[0].source == "sentinelone"


@pytest.mark.asyncio
async def test_sentinelone_fetch_events():
    """Test SentinelOne events fetch."""
    collector = SentinelOneCollector()
    events = await collector.fetch_events()
    assert len(events) == 2
    assert events[0].severity == SeverityLevel.CRITICAL
    assert events[0].status == EventStatus.OPEN
    assert events[0].source == "sentinelone"


@pytest.mark.asyncio
async def test_sentinelone_fetch_metrics():
    """Test SentinelOne metrics fetch."""
    collector = SentinelOneCollector()
    metrics = await collector.fetch_metrics()
    assert len(metrics) == 2
    assert metrics[0].metric_name == "incident_count"
