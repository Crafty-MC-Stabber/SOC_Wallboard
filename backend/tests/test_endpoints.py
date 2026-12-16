"""
Unit tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    assert "version" in response.json()


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "collectors" in data


def test_integrations_endpoint():
    """Test integrations endpoint."""
    response = client.get("/api/integrations")
    assert response.status_code == 200
    data = response.json()
    assert "integrations" in data
    assert len(data["integrations"]) == 3


@pytest.mark.asyncio
async def test_wallboard_summary_endpoint():
    """Test wallboard summary endpoint."""
    response = client.get("/api/wallboard/summary")
    assert response.status_code == 200
    data = response.json()
    assert "critical_incidents" in data
    assert "high_incidents" in data
    assert "offline_devices" in data


@pytest.mark.asyncio
async def test_wallboard_sites_endpoint():
    """Test wallboard sites endpoint."""
    response = client.get("/api/wallboard/sites")
    assert response.status_code == 200
    data = response.json()
    assert "sites" in data
    assert len(data["sites"]) >= 1


@pytest.mark.asyncio
async def test_wallboard_events_endpoint():
    """Test wallboard events endpoint."""
    response = client.get("/api/wallboard/events")
    assert response.status_code == 200
    data = response.json()
    assert "events" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_wallboard_assets_attention_endpoint():
    """Test assets needing attention endpoint."""
    response = client.get("/api/wallboard/assets/attention")
    assert response.status_code == 200
    data = response.json()
    assert "assets" in data
