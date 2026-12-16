"""
Normalization layer: Convert vendor payloads to common models.

This module provides functions to normalize data from each collector
into our standard schemas for storage in the database.
"""

from datetime import datetime, timedelta
from typing import List, Optional
from app.schemas import (
    NormalizedAsset, NormalizedEvent, NormalizedMetric, NormalizedSite,
    SeverityLevel, EventStatus, HealthStatus
)


def normalize_sentinelone_threats(threats: List[dict]) -> List[NormalizedEvent]:
    """Convert SentinelOne threat data to normalized events."""
    events = []
    
    for threat in threats:
        severity = SeverityLevel.MEDIUM
        if threat.get("threatLevel") == "critical":
            severity = SeverityLevel.CRITICAL
        elif threat.get("threatLevel") == "high":
            severity = SeverityLevel.HIGH
        elif threat.get("threatLevel") == "low":
            severity = SeverityLevel.LOW
        
        event = NormalizedEvent(
            id=f"s1_threat_{threat.get('id')}",
            source="sentinelone",
            asset_vendor_id=threat.get("agentId"),
            severity=severity,
            status=EventStatus.OPEN,
            title=threat.get("threatName", "Unknown Threat"),
            description=threat.get("description"),
            event_type="threat",
            timestamp=datetime.fromisoformat(threat.get("createdAt", datetime.utcnow().isoformat())),
            raw_json=threat
        )
        events.append(event)
    
    return events


def normalize_sentinelone_incidents(incidents: List[dict]) -> List[NormalizedEvent]:
    """Convert SentinelOne incident data to normalized events."""
    events = []
    
    for incident in incidents:
        severity_map = {
            1: SeverityLevel.INFO,
            2: SeverityLevel.LOW,
            3: SeverityLevel.MEDIUM,
            4: SeverityLevel.HIGH,
            5: SeverityLevel.CRITICAL,
        }
        severity = severity_map.get(incident.get("incidentSeverity", 2), SeverityLevel.MEDIUM)
        
        status_map = {
            "unresolved": EventStatus.OPEN,
            "in_progress": EventStatus.ACKNOWLEDGED,
            "resolved": EventStatus.RESOLVED,
        }
        status = status_map.get(incident.get("status", "unresolved"), EventStatus.OPEN)
        
        event = NormalizedEvent(
            id=f"s1_incident_{incident.get('id')}",
            source="sentinelone",
            asset_vendor_id=incident.get("agentId"),
            severity=severity,
            status=status,
            title=incident.get("incidentName", "Unknown Incident"),
            description=incident.get("description"),
            event_type="incident",
            timestamp=datetime.fromisoformat(incident.get("createdAt", datetime.utcnow().isoformat())),
            raw_json=incident
        )
        events.append(event)
    
    return events


def normalize_sentinelone_agents(agents: List[dict]) -> List[NormalizedAsset]:
    """Convert SentinelOne agent data to normalized assets."""
    assets = []
    
    for agent in agents:
        health = HealthStatus.HEALTHY
        if agent.get("isActive") is False:
            health = HealthStatus.OFFLINE
        elif agent.get("threatLevel") and agent.get("threatLevel") in ["high", "critical"]:
            health = HealthStatus.WARNING
        
        asset = NormalizedAsset(
            id=f"s1_agent_{agent.get('id')}",
            source="sentinelone",
            vendor_id=agent.get("id"),
            name=agent.get("computerName", "Unknown Agent"),
            type="endpoint",
            health=health,
            ip_address=agent.get("ipAddress"),
            mac_address=agent.get("macAddress"),
            last_seen=datetime.fromisoformat(agent.get("lastActiveDate", datetime.utcnow().isoformat())) if agent.get("lastActiveDate") else None,
            raw_json=agent
        )
        assets.append(asset)
    
    return assets


def normalize_unifi_sites(sites: List[dict]) -> List[NormalizedSite]:
    """Convert UniFi site data to normalized sites."""
    normalized = []
    
    for site in sites:
        site_data = NormalizedSite(
            id=f"unifi_site_{site.get('id')}",
            source="unifi_cloud",
            name=site.get("name", "Unknown Site"),
            location=site.get("location", ""),
            health=HealthStatus.HEALTHY if site.get("health", {}).get("status") == "ok" else HealthStatus.WARNING,
            device_count=site.get("device_count", 0),
            critical_issues=site.get("critical_issues", 0),
            raw_json=site
        )
        normalized.append(site_data)
    
    return normalized


def normalize_unifi_devices(devices: List[dict], site_id: Optional[str] = None) -> List[NormalizedAsset]:
    """Convert UniFi device data to normalized assets."""
    assets = []
    type_map = {
        "gateway": "gateway",
        "switch": "switch",
        "ap": "access_point",
        "client": "client",
    }
    
    for device in devices:
        device_type = type_map.get(device.get("type", "").lower(), "unknown")
        
        health = HealthStatus.HEALTHY
        if device.get("status") == "offline":
            health = HealthStatus.OFFLINE
        elif device.get("status") in ["updating", "configuring"]:
            health = HealthStatus.WARNING
        
        asset = NormalizedAsset(
            id=f"unifi_device_{device.get('id')}",
            source="unifi_cloud",
            site_id=f"unifi_site_{site_id}" if site_id else None,
            vendor_id=device.get("id"),
            name=device.get("name", device.get("mac", "Unknown Device")),
            type=device_type,
            health=health,
            ip_address=device.get("ip"),
            mac_address=device.get("mac"),
            last_seen=datetime.fromisoformat(device.get("lastSeen", datetime.utcnow().isoformat())) if device.get("lastSeen") else None,
            raw_json=device
        )
        assets.append(asset)
    
    return assets


def normalize_unifi_metrics(metrics: List[dict]) -> List[NormalizedMetric]:
    """Convert UniFi metrics to normalized format."""
    normalized = []
    
    for metric in metrics:
        m = NormalizedMetric(
            id=f"unifi_metric_{metric.get('id')}",
            source="unifi_cloud",
            asset_vendor_id=metric.get("device_id"),
            metric_name=metric.get("name"),
            value=metric.get("value", 0.0),
            unit=metric.get("unit"),
            timestamp=datetime.fromisoformat(metric.get("timestamp", datetime.utcnow().isoformat())),
            raw_json=metric
        )
        normalized.append(m)
    
    return normalized


def normalize_wallboard_summary(
    critical_count: int = 0,
    high_count: int = 0,
    medium_count: int = 0,
    low_count: int = 0,
    offline_devices: int = 0,
    failed_sites: int = 0,
    total_events_today: int = 0,
) -> dict:
    """Create normalized wallboard summary state."""
    return {
        "critical_incidents": critical_count,
        "high_incidents": high_count,
        "medium_incidents": medium_count,
        "low_incidents": low_count,
        "offline_devices": offline_devices,
        "failed_sites": failed_sites,
        "total_events_today": total_events_today,
        "last_updated": datetime.utcnow(),
    }
