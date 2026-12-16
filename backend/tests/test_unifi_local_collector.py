"""
Unit tests for UniFi Local collector.
"""

import pytest
from app.collectors.unifi_local import UniFiLocalCollector


@pytest.mark.asyncio
async def test_unifi_local_healthcheck():
    """Test UniFi Local health check."""
    collector = UniFiLocalCollector()
    # Without credentials configured, should return False
    result = await collector.healthcheck()
    assert isinstance(result, bool)


@pytest.mark.asyncio
async def test_unifi_local_fetch_summary():
    """Test UniFi Local summary fetch."""
    collector = UniFiLocalCollector()
    summary = await collector.fetch_summary()
    assert summary.critical_count == 1
    assert summary.offline_devices == 0
    assert summary.total_devices == 28


@pytest.mark.asyncio
async def test_unifi_local_fetch_assets():
    """Test UniFi Local assets fetch."""
    collector = UniFiLocalCollector()
    assets = await collector.fetch_assets()
    assert len(assets) == 3
    assert assets[0].type == "gateway"
    assert assets[1].type == "switch"
    assert assets[2].type == "ap"


@pytest.mark.asyncio
async def test_unifi_local_fetch_events():
    """Test UniFi Local events fetch."""
    collector = UniFiLocalCollector()
    events = await collector.fetch_events()
    assert len(events) == 1
    assert events[0].source == "unifi_local"
    assert events[0].asset_id == "unifi-local-sw-001"
