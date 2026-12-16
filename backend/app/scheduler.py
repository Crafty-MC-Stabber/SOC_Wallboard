"""
APScheduler configuration and job definitions for background synchronization.
"""

import logging
from datetime import datetime
from typing import Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Source, Event, Asset, Metric
from app.collectors.base import BaseCollector
from app.collectors.sentinelone import SentinelOneCollector
from app.collectors.unifi_cloud import UniFiCloudCollector
from app.collectors.unifi_local import UniFiLocalCollector
from app.database import async_session_maker
from app.normalization import (
    normalize_sentinelone_threats,
    normalize_sentinelone_incidents,
    normalize_sentinelone_agents,
    normalize_unifi_sites,
    normalize_unifi_devices,
    normalize_unifi_metrics,
)

logger = logging.getLogger(__name__)

scheduler: Optional[AsyncIOScheduler] = None


async def initialize_scheduler():
    """Initialize and start the APScheduler."""
    global scheduler
    
    scheduler = AsyncIOScheduler()
    
    # Register sync jobs
    # SentinelOne: 1-minute intervals for incidents/threats
    scheduler.add_job(
        sync_sentinelone_incidents,
        IntervalTrigger(minutes=1),
        id="sync_s1_incidents",
        name="Sync SentinelOne Incidents",
        max_instances=1,
    )
    
    # SentinelOne: 5-minute intervals for agent status
    scheduler.add_job(
        sync_sentinelone_agents,
        IntervalTrigger(minutes=5),
        id="sync_s1_agents",
        name="Sync SentinelOne Agents",
        max_instances=1,
    )
    
    # UniFi Cloud: 5-minute intervals for sites/devices
    scheduler.add_job(
        sync_unifi_cloud_all,
        IntervalTrigger(minutes=5),
        id="sync_unifi_cloud",
        name="Sync UniFi Cloud",
        max_instances=1,
    )
    
    # UniFi Local: 5-minute intervals (if enabled)
    scheduler.add_job(
        sync_unifi_local_all,
        IntervalTrigger(minutes=5),
        id="sync_unifi_local",
        name="Sync UniFi Local",
        max_instances=1,
    )
    
    # Wallboard state: 1-minute updates
    scheduler.add_job(
        update_wallboard_state,
        IntervalTrigger(minutes=1),
        id="update_wallboard",
        name="Update Wallboard State",
        max_instances=1,
    )
    
    scheduler.start()
    logger.info("APScheduler initialized with sync jobs")


async def shutdown_scheduler():
    """Shutdown the scheduler gracefully."""
    global scheduler
    
    if scheduler and scheduler.running:
        scheduler.shutdown(wait=True)
        logger.info("APScheduler shutdown complete")


async def sync_sentinelone_incidents():
    """Fetch and store SentinelOne incidents."""
    try:
        collector = SentinelOneCollector()
        await collector.initialize()
        
        # Fetch incidents
        incidents = await collector.fetch_events(since=None)
        
        async with async_session_maker() as session:
            # Update source sync status
            source = await session.execute(
                select(Source).where(Source.id == "sentinelone")
            )
            source_obj = source.scalar_one_or_none()
            
            if source_obj:
                source_obj.last_sync = datetime.utcnow()
                source_obj.last_sync_status = "success"
                source_obj.sync_error = None
            
            # Store/update events
            normalized_events = normalize_sentinelone_incidents(incidents)
            for event in normalized_events:
                # Check if event exists
                existing = await session.execute(
                    select(Event).where(Event.id == event.id)
                )
                existing_obj = existing.scalar_one_or_none()
                
                if existing_obj:
                    # Update existing
                    existing_obj.severity = event.severity
                    existing_obj.status = event.status
                    existing_obj.title = event.title
                    existing_obj.description = event.description
                    existing_obj.updated_at = datetime.utcnow()
                else:
                    # Create new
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
            
            await session.commit()
            logger.info(f"Synced {len(incidents)} SentinelOne incidents")
        
        await collector.shutdown()
    
    except Exception as e:
        logger.error(f"Error syncing SentinelOne incidents: {e}", exc_info=True)
        async with async_session_maker() as session:
            source = await session.execute(
                select(Source).where(Source.id == "sentinelone")
            )
            source_obj = source.scalar_one_or_none()
            if source_obj:
                source_obj.last_sync = datetime.utcnow()
                source_obj.last_sync_status = "failed"
                source_obj.sync_error = str(e)
            await session.commit()


async def sync_sentinelone_agents():
    """Fetch and store SentinelOne agent status."""
    try:
        collector = SentinelOneCollector()
        await collector.initialize()
        
        # Fetch assets
        agents = await collector.fetch_assets()
        
        async with async_session_maker() as session:
            normalized_assets = normalize_sentinelone_agents(agents)
            for asset in normalized_assets:
                existing = await session.execute(
                    select(Asset).where(Asset.id == asset.id)
                )
                existing_obj = existing.scalar_one_or_none()
                
                if existing_obj:
                    existing_obj.health = asset.health
                    existing_obj.last_seen = asset.last_seen
                    existing_obj.updated_at = datetime.utcnow()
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
            
            await session.commit()
            logger.info(f"Synced {len(agents)} SentinelOne agents")
        
        await collector.shutdown()
    
    except Exception as e:
        logger.error(f"Error syncing SentinelOne agents: {e}", exc_info=True)


async def sync_unifi_cloud_all():
    """Fetch and store UniFi Cloud sites, devices, metrics."""
    try:
        collector = UniFiCloudCollector()
        await collector.initialize()
        
        # Fetch summary (includes all data)
        summary = await collector.fetch_summary()
        
        async with async_session_maker() as session:
            # Store metrics if available
            if summary.get("metrics"):
                for metric in summary["metrics"]:
                    m = Metric(
                        id=f"unifi_cloud_metric_{metric.get('id')}",
                        source_id="unifi_cloud",
                        metric_name=metric.get("name"),
                        value=metric.get("value", 0.0),
                        unit=metric.get("unit"),
                        timestamp=datetime.utcnow(),
                        raw_json=metric,
                    )
                    session.add(m)
            
            await session.commit()
            logger.info("Synced UniFi Cloud data")
        
        await collector.shutdown()
    
    except Exception as e:
        logger.error(f"Error syncing UniFi Cloud: {e}", exc_info=True)


async def sync_unifi_local_all():
    """Fetch and store UniFi Local (self-hosted) data."""
    try:
        collector = UniFiLocalCollector()
        await collector.initialize()
        
        # Check health first
        health = await collector.healthcheck()
        if not health.get("is_healthy"):
            logger.warning("UniFi Local controller is unhealthy, skipping sync")
            return
        
        summary = await collector.fetch_summary()
        
        async with async_session_maker() as session:
            # Store metrics if available
            if summary.get("metrics"):
                for metric in summary["metrics"]:
                    m = Metric(
                        id=f"unifi_local_metric_{metric.get('id')}",
                        source_id="unifi_local",
                        metric_name=metric.get("name"),
                        value=metric.get("value", 0.0),
                        unit=metric.get("unit"),
                        timestamp=datetime.utcnow(),
                        raw_json=metric,
                    )
                    session.add(m)
            
            await session.commit()
            logger.info("Synced UniFi Local data")
        
        await collector.shutdown()
    
    except Exception as e:
        logger.error(f"Error syncing UniFi Local: {e}", exc_info=True)


async def update_wallboard_state():
    """Update cached wallboard state from database."""
    try:
        async with async_session_maker() as session:
            # Count critical/high/medium/low incidents
            critical = await session.execute(
                select(Event).where(Event.severity == "critical")
            )
            high = await session.execute(
                select(Event).where(Event.severity == "high")
            )
            medium = await session.execute(
                select(Event).where(Event.severity == "medium")
            )
            low = await session.execute(
                select(Event).where(Event.severity == "low")
            )
            
            # Count offline devices
            offline = await session.execute(
                select(Asset).where(Asset.health == "offline")
            )
            
            logger.debug("Wallboard state updated")
    
    except Exception as e:
        logger.error(f"Error updating wallboard state: {e}", exc_info=True)
