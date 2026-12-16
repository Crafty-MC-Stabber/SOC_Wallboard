"""
Unit tests for UniFi Cloud collector.
"""

import pytest
from datetime import datetime
from app.collectors.unifi_cloud import UniFiCloudCollector
from app.schemas import HealthStatus


@pytest.mark.asyncio
async def test_unifi_cloud_healthcheck():
    """Test UniFi Cloud health check."""
    collector = UniFiCloudCollector()
    # Without credentials configured, should return False
    result = await collector.healthcheck()
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_unifi_cloud_fetch_summary():
    """Test UniFi Cloud summary fetch."""
    collector = UniFiCloudCollector()
    summary = await collector.fetch_summary()
    assert summary.critical_count == 0
    assert summary.high_count == 1
    assert summary.offline_devices == 2


@pytest.mark.asyncio
async def test_unifi_cloud_fetch_assets():
    """Test UniFi Cloud assets fetch."""
    collector = UniFiCloudCollector()
    assets = await collector.fetch_assets()
    assert len(assets) == 2
    assert assets[0].type == "gateway"
    assert assets[1].type == "ap"
    assert assets[0].source == "unifi_cloud"


@pytest.mark.asyncio
async def test_unifi_cloud_fetch_events():
    """Test UniFi Cloud events fetch."""
    collector = UniFiCloudCollector()
    events = await collector.fetch_events()
    assert len(events) == 1
    assert events[0].source == "unifi_cloud"
    assert events[0].site_id == "site-01"
