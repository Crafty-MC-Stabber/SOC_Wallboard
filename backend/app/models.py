"""
SQLAlchemy ORM models for normalized data entities.
"""

from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship

from app.database import Base
from app.schemas import SeverityLevel, EventStatus, HealthStatus


class Source(Base):
    """Vendor integration source (SentinelOne, UniFi Cloud, UniFi Local)."""

    __tablename__ = "sources"

    id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    type = Column(String(50), nullable=False)  # sentinelone, unifi_cloud, unifi_local
    is_enabled = Column(Boolean, default=True)
    last_sync = Column(DateTime, nullable=True)
    last_sync_status = Column(String(50), default="unknown")  # success, failed, running
    sync_error = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sites = relationship("Site", back_populates="source", cascade="all, delete-orphan")
    assets = relationship("Asset", back_populates="source", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="source", cascade="all, delete-orphan")
    metrics = relationship("Metric", back_populates="source", cascade="all, delete-orphan")


class Site(Base):
    """Site or location entity (from UniFi or logical grouping)."""

    __tablename__ = "sites"

    id = Column(String(100), primary_key=True)
    source_id = Column(String(50), ForeignKey("sources.id"), nullable=False)
    name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    health = Column(SQLEnum(HealthStatus), default=HealthStatus.UNKNOWN)
    device_count = Column(Integer, default=0)
    critical_issues = Column(Integer, default=0)
    raw_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    source = relationship("Source", back_populates="sites")
    assets = relationship("Asset", back_populates="site", cascade="all, delete-orphan")
    events = relationship("Event", back_populates="site", cascade="all, delete-orphan")


class Asset(Base):
    """Asset entity: endpoints, gateways, switches, APs, clients."""

    __tablename__ = "assets"

    id = Column(String(100), primary_key=True)
    source_id = Column(String(50), ForeignKey("sources.id"), nullable=False)
    site_id = Column(String(100), ForeignKey("sites.id"), nullable=True)
    vendor_id = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)  # endpoint, gateway, switch, ap, client
    health = Column(SQLEnum(HealthStatus), default=HealthStatus.UNKNOWN)
    ip_address = Column(String(50), nullable=True)
    mac_address = Column(String(50), nullable=True)
    last_seen = Column(DateTime, nullable=True)
    raw_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    source = relationship("Source", back_populates="assets")
    site = relationship("Site", back_populates="assets")
    events = relationship("Event", back_populates="asset", cascade="all, delete-orphan")


class Event(Base):
    """Event entity: threats, outages, alerts, state changes."""

    __tablename__ = "events"

    id = Column(String(100), primary_key=True)
    source_id = Column(String(50), ForeignKey("sources.id"), nullable=False)
    asset_id = Column(String(100), ForeignKey("assets.id"), nullable=True)
    site_id = Column(String(100), ForeignKey("sites.id"), nullable=True)
    severity = Column(SQLEnum(SeverityLevel), nullable=False)
    status = Column(SQLEnum(EventStatus), default=EventStatus.OPEN)
    title = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
    event_type = Column(String(100), nullable=True)  # threat, outage, alert, etc.
    timestamp = Column(DateTime, nullable=False)
    acknowledged_at = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    raw_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    source = relationship("Source", back_populates="events")
    asset = relationship("Asset", back_populates="events")
    site = relationship("Site", back_populates="events")


class Metric(Base):
    """Metric entity: time-series measurements and counts."""

    __tablename__ = "metrics"

    id = Column(String(100), primary_key=True)
    source_id = Column(String(50), ForeignKey("sources.id"), nullable=False)
    asset_id = Column(String(100), ForeignKey("assets.id"), nullable=True)
    site_id = Column(String(100), ForeignKey("sites.id"), nullable=True)
    metric_name = Column(String(100), nullable=False)
    value = Column(Float, nullable=False)
    unit = Column(String(50), nullable=True)
    timestamp = Column(DateTime, nullable=False)
    raw_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    source = relationship("Source", back_populates="metrics")


class WallboardState(Base):
    """Cached wallboard state for performance."""

    __tablename__ = "wallboard_state"

    id = Column(String(50), primary_key=True)
    critical_incidents = Column(Integer, default=0)
    high_incidents = Column(Integer, default=0)
    medium_incidents = Column(Integer, default=0)
    low_incidents = Column(Integer, default=0)
    offline_devices = Column(Integer, default=0)
    failed_sites = Column(Integer, default=0)
    total_events_today = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<WallboardState(critical={self.critical_incidents}, high={self.high_incidents})>"
