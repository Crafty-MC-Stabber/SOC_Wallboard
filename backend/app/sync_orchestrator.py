"""
Sync orchestrator: Central point for manual and scheduled syncs.
Coordinates data collection from all sources into normalized database models.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session_maker
from app.models import Source, Site, Asset, Event, Metric
from app.collectors.base import BaseCollector
from app.collectors.sentinelone import SentinelOneCollector
from app.collectors.unifi_cloud import UniFiCloudCollector
from app.collectors.unifi_local import UniFiLocalCollector
from app.normalization import (
    normalize_sentinelone_threats,
    normalize_sentinelone_incidents,
    normalize_sentinelone_agents,
    normalize_unifi_sites,
    normalize_unifi_devices,
    normalize_unifi_metrics,
    normalize_wallboard_summary,
)

logger = logging.getLogger(__name__)


class SyncOrchestrator:
    """Orchestrates data synchronization from multiple sources."""

    def __init__(self):
        self.sources: Dict[str, BaseCollector] = {
            "sentinelone": SentinelOneCollector(),
            "unifi_cloud": UniFiCloudCollector(),
            "unifi_local": UniFiLocalCollector(),
        }
        self.sync_results = {}

    async def initialize_sources(self):
        """Initialize all collectors."""
        for name, collector in self.sources.items():
            try:
                await collector.initialize()
                logger.info(f"Initialized {name} collector")
            except Exception as e:
                logger.warning(f"Failed to initialize {name}: {e}")

    async def shutdown_sources(self):
        """Shutdown all collectors."""
        for name, collector in self.sources.items():
            try:
                await collector.shutdown()
                logger.info(f"Shut down {name} collector")
            except Exception as e:
                logger.warning(f"Error shutting down {name}: {e}")

    async def sync_all(self) -> Dict:
        """Execute full sync from all sources."""
        logger.info("Starting full synchronization")
        
        await self.initialize_sources()
        
        try:
            async with async_session_maker() as session:
                await self._sync_sentinelone(session)
                await self._sync_unifi_cloud(session)
                await self._sync_unifi_local(session)
                await self._update_wallboard_state(session)
                
                await session.commit()
                logger.info("Full synchronization completed successfully")
        
        except Exception as e:
            logger.error(f"Sync failed: {e}", exc_info=True)
            self.sync_results["error"] = str(e)
        
        finally:
            await self.shutdown_sources()
        
        return self.sync_results

    async def _sync_sentinelone(self, session: AsyncSession):
        """Sync SentinelOne data."""
        logger.info("Syncing SentinelOne...")
        try:
            collector = self.sources["sentinelone"]
            
            # Ensure source exists
            source = await session.execute(
                select(Source).where(Source.id == "sentinelone")
            )
            source_obj = source.scalar_one_or_none()
            
            if not source_obj:
                source_obj = Source(
                    id="sentinelone",
                    name="SentinelOne",
                    type="sentinelone",
                    is_enabled=True,
                )
                session.add(source_obj)

            # Fetch and normalize incidents
            incidents = await collector.fetch_events(since=None)
            normalized_incidents = normalize_sentinelone_incidents(incidents)
            
            incident_count = 0
            for event in normalized_incidents:
                existing = await session.execute(
                    select(Event).where(Event.id == event.id)
                )
                if not existing.scalar_one_or_none():
                    db_event = Event(
                        id=event.id,
                        source_id="sentinelone",
                        severity=event.severity,
                        status=event.status,
                        title=event.title,
                        description=event.description,
                        event_type=event.event_type,
                        timestamp=event.timestamp,
                        raw_json=event.raw_json,
                    )
                    session.add(db_event)
                    incident_count += 1
            
            # Fetch and normalize agents
            agents = await collector.fetch_assets()
            normalized_agents = normalize_sentinelone_agents(agents)
            
            agent_count = 0
            for asset in normalized_agents:
                existing = await session.execute(
                    select(Asset).where(Asset.id == asset.id)
                )
                existing_obj = existing.scalar_one_or_none()
                
                if existing_obj:
                    existing_obj.health = asset.health
                    existing_obj.last_seen = asset.last_seen
                else:
                    db_asset = Asset(
                        id=asset.id,
                        source_id="sentinelone",
                        vendor_id=asset.vendor_id,
                        name=asset.name,
                        type=asset.type,
                        health=asset.health,
                        ip_address=asset.ip_address,
                        mac_address=asset.mac_address,
                        last_seen=asset.last_seen,
                        raw_json=asset.raw_json,
                    )
                    session.add(db_asset)
                    agent_count += 1
            
            # Update source sync status
            source_obj.last_sync = datetime.utcnow()
            source_obj.last_sync_status = "success"
            source_obj.sync_error = None
            
            self.sync_results["sentinelone"] = {
                "incidents": incident_count,
                "agents": agent_count,
                "status": "success",
            }
            
            logger.info(f"SentinelOne sync complete: {incident_count} incidents, {agent_count} agents")
        
        except Exception as e:
            logger.error(f"SentinelOne sync failed: {e}", exc_info=True)
            self.sync_results["sentinelone"] = {"status": "failed", "error": str(e)}
            
            # Update source error status
            source = await session.execute(
                select(Source).where(Source.id == "sentinelone")
            )
            source_obj = source.scalar_one_or_none()
            if source_obj:
                source_obj.last_sync = datetime.utcnow()
                source_obj.last_sync_status = "failed"
                source_obj.sync_error = str(e)

    async def _sync_unifi_cloud(self, session: AsyncSession):
        """Sync UniFi Cloud data."""
        logger.info("Syncing UniFi Cloud...")
        try:
            collector = self.sources["unifi_cloud"]
            
            # Ensure source exists
            source = await session.execute(
                select(Source).where(Source.id == "unifi_cloud")
            )
            source_obj = source.scalar_one_or_none()
            
            if not source_obj:
                source_obj = Source(
                    id="unifi_cloud",
                    name="UniFi Cloud",
                    type="unifi_cloud",
                    is_enabled=True,
                )
                session.add(source_obj)

            # Fetch summary data
            summary = await collector.fetch_summary()
            
            site_count = 0
            device_count = 0
            
            # Store sites
            for site_data in summary.get("sites", []):
                existing = await session.execute(
                    select(Site).where(Site.id == f"unifi_site_{site_data.get('id')}")
                )
                if not existing.scalar_one_or_none():
                    db_site = Site(
                        id=f"unifi_site_{site_data.get('id')}",
                        source_id="unifi_cloud",
                        name=site_data.get("name", "Unknown"),
                        location=site_data.get("location"),
                        raw_json=site_data,
                    )
                    session.add(db_site)
                    site_count += 1
            
            # Store devices
            for device_data in summary.get("devices", []):
                existing = await session.execute(
                    select(Asset).where(Asset.id == f"unifi_device_{device_data.get('id')}")
                )
                if not existing.scalar_one_or_none():
                    db_asset = Asset(
                        id=f"unifi_device_{device_data.get('id')}",
                        source_id="unifi_cloud",
                        vendor_id=device_data.get("id"),
                        name=device_data.get("name", "Unknown"),
                        type=device_data.get("type", "unknown"),
                        ip_address=device_data.get("ip"),
                        mac_address=device_data.get("mac"),
                        raw_json=device_data,
                    )
                    session.add(db_asset)
                    device_count += 1
            
            # Update source sync status
            source_obj.last_sync = datetime.utcnow()
            source_obj.last_sync_status = "success"
            source_obj.sync_error = None
            
            self.sync_results["unifi_cloud"] = {
                "sites": site_count,
                "devices": device_count,
                "status": "success",
            }
            
            logger.info(f"UniFi Cloud sync complete: {site_count} sites, {device_count} devices")
        
        except Exception as e:
            logger.error(f"UniFi Cloud sync failed: {e}", exc_info=True)
            self.sync_results["unifi_cloud"] = {"status": "failed", "error": str(e)}

    async def _sync_unifi_local(self, session: AsyncSession):
        """Sync UniFi Local (self-hosted) data."""
        logger.info("Syncing UniFi Local...")
        try:
            collector = self.sources["unifi_local"]
            
            # Check health
            health = await collector.healthcheck()
            if not health.get("is_healthy"):
                logger.warning("UniFi Local controller is unhealthy")
                self.sync_results["unifi_local"] = {
                    "status": "skipped",
                    "reason": "Controller unhealthy",
                }
                return
            
            # Ensure source exists
            source = await session.execute(
                select(Source).where(Source.id == "unifi_local")
            )
            source_obj = source.scalar_one_or_none()
            
            if not source_obj:
                source_obj = Source(
                    id="unifi_local",
                    name="UniFi Local",
                    type="unifi_local",
                    is_enabled=True,
                )
                session.add(source_obj)

            # Fetch summary data
            summary = await collector.fetch_summary()
            
            site_count = 0
            device_count = 0
            
            # Store sites
            for site_data in summary.get("sites", []):
                existing = await session.execute(
                    select(Site).where(Site.id == f"unifi_local_site_{site_data.get('id')}")
                )
                if not existing.scalar_one_or_none():
                    db_site = Site(
                        id=f"unifi_local_site_{site_data.get('id')}",
                        source_id="unifi_local",
                        name=site_data.get("name", "Unknown"),
                        location=site_data.get("location"),
                        raw_json=site_data,
                    )
                    session.add(db_site)
                    site_count += 1
            
            # Store devices
            for device_data in summary.get("devices", []):
                existing = await session.execute(
                    select(Asset).where(Asset.id == f"unifi_local_device_{device_data.get('id')}")
                )
                if not existing.scalar_one_or_none():
                    db_asset = Asset(
                        id=f"unifi_local_device_{device_data.get('id')}",
                        source_id="unifi_local",
                        vendor_id=device_data.get("id"),
                        name=device_data.get("name", "Unknown"),
                        type=device_data.get("type", "unknown"),
                        ip_address=device_data.get("ip"),
                        mac_address=device_data.get("mac"),
                        raw_json=device_data,
                    )
                    session.add(db_asset)
                    device_count += 1
            
            # Update source sync status
            source_obj.last_sync = datetime.utcnow()
            source_obj.last_sync_status = "success"
            source_obj.sync_error = None
            
            self.sync_results["unifi_local"] = {
                "sites": site_count,
                "devices": device_count,
                "status": "success",
            }
            
            logger.info(f"UniFi Local sync complete: {site_count} sites, {device_count} devices")
        
        except Exception as e:
            logger.error(f"UniFi Local sync failed: {e}", exc_info=True)
            self.sync_results["unifi_local"] = {"status": "failed", "error": str(e)}

    async def _update_wallboard_state(self, session: AsyncSession):
        """Update wallboard summary statistics."""
        try:
            # Count events by severity
            critical_result = await session.execute(
                select(Event).where(Event.severity == "critical")
            )
            high_result = await session.execute(
                select(Event).where(Event.severity == "high")
            )
            offline_result = await session.execute(
                select(Asset).where(Asset.health == "offline")
            )
            
            critical_count = len(critical_result.scalars().all())
            high_count = len(high_result.scalars().all())
            offline_count = len(offline_result.scalars().all())
            
            logger.info(
                f"Wallboard state: {critical_count} critical, {high_count} high, "
                f"{offline_count} offline devices"
            )
        
        except Exception as e:
            logger.error(f"Failed to update wallboard state: {e}", exc_info=True)
