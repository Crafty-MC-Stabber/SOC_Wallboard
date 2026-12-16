"""
Initial migration: Create all tables.

Revision ID: 001_initial
Revises: 
Create Date: 2024-12-16 17:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create initial schema."""
    # Create ENUM types
    op.execute("""
        CREATE TYPE severity_level AS ENUM ('critical', 'high', 'medium', 'low', 'info');
    """)
    op.execute("""
        CREATE TYPE event_status AS ENUM ('open', 'acknowledged', 'resolved', 'suppressed');
    """)
    op.execute("""
        CREATE TYPE health_status AS ENUM ('healthy', 'warning', 'critical', 'offline', 'unknown');
    """)

    # Create sources table
    op.create_table(
        "sources",
        sa.Column("id", sa.String(50), nullable=False),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=True, server_default="true"),
        sa.Column("last_sync", sa.DateTime(), nullable=True),
        sa.Column("last_sync_status", sa.String(50), nullable=True, server_default="unknown"),
        sa.Column("sync_error", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create sites table
    op.create_table(
        "sites",
        sa.Column("id", sa.String(100), nullable=False),
        sa.Column("source_id", sa.String(50), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("health", sa.Enum("healthy", "warning", "critical", "offline", "unknown", name="health_status"), nullable=True),
        sa.Column("device_count", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("critical_issues", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("raw_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create assets table
    op.create_table(
        "assets",
        sa.Column("id", sa.String(100), nullable=False),
        sa.Column("source_id", sa.String(50), nullable=False),
        sa.Column("site_id", sa.String(100), nullable=True),
        sa.Column("vendor_id", sa.String(255), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("type", sa.String(50), nullable=False),
        sa.Column("health", sa.Enum("healthy", "warning", "critical", "offline", "unknown", name="health_status"), nullable=True),
        sa.Column("ip_address", sa.String(50), nullable=True),
        sa.Column("mac_address", sa.String(50), nullable=True),
        sa.Column("last_seen", sa.DateTime(), nullable=True),
        sa.Column("raw_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create events table
    op.create_table(
        "events",
        sa.Column("id", sa.String(100), nullable=False),
        sa.Column("source_id", sa.String(50), nullable=False),
        sa.Column("asset_id", sa.String(100), nullable=True),
        sa.Column("site_id", sa.String(100), nullable=True),
        sa.Column("severity", sa.Enum("critical", "high", "medium", "low", "info", name="severity_level"), nullable=False),
        sa.Column("status", sa.Enum("open", "acknowledged", "resolved", "suppressed", name="event_status"), nullable=True, server_default="open"),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("description", sa.String(1000), nullable=True),
        sa.Column("event_type", sa.String(100), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("acknowledged_at", sa.DateTime(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(), nullable=True),
        sa.Column("raw_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["asset_id"], ["assets.id"], ),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create metrics table
    op.create_table(
        "metrics",
        sa.Column("id", sa.String(100), nullable=False),
        sa.Column("source_id", sa.String(50), nullable=False),
        sa.Column("asset_id", sa.String(100), nullable=True),
        sa.Column("site_id", sa.String(100), nullable=True),
        sa.Column("metric_name", sa.String(100), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("unit", sa.String(50), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
        sa.Column("raw_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["asset_id"], ["assets.id"], ),
        sa.ForeignKeyConstraint(["site_id"], ["sites.id"], ),
        sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create wallboard_state table
    op.create_table(
        "wallboard_state",
        sa.Column("id", sa.String(50), nullable=False),
        sa.Column("critical_incidents", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("high_incidents", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("medium_incidents", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("low_incidents", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("offline_devices", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("failed_sites", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("total_events_today", sa.Integer(), nullable=True, server_default="0"),
        sa.Column("last_updated", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    # Create indexes for performance
    op.create_index("ix_sites_source_id", "sites", ["source_id"])
    op.create_index("ix_assets_source_id", "assets", ["source_id"])
    op.create_index("ix_assets_site_id", "assets", ["site_id"])
    op.create_index("ix_assets_health", "assets", ["health"])
    op.create_index("ix_events_source_id", "events", ["source_id"])
    op.create_index("ix_events_severity", "events", ["severity"])
    op.create_index("ix_events_status", "events", ["status"])
    op.create_index("ix_events_timestamp", "events", ["timestamp"])
    op.create_index("ix_metrics_source_id", "metrics", ["source_id"])
    op.create_index("ix_metrics_timestamp", "metrics", ["timestamp"])


def downgrade() -> None:
    """Drop all tables."""
    op.drop_index("ix_metrics_timestamp")
    op.drop_index("ix_metrics_source_id")
    op.drop_index("ix_events_timestamp")
    op.drop_index("ix_events_status")
    op.drop_index("ix_events_severity")
    op.drop_index("ix_events_source_id")
    op.drop_index("ix_assets_health")
    op.drop_index("ix_assets_site_id")
    op.drop_index("ix_assets_source_id")
    op.drop_index("ix_sites_source_id")
    op.drop_table("wallboard_state")
    op.drop_table("metrics")
    op.drop_table("events")
    op.drop_table("assets")
    op.drop_table("sites")
    op.drop_table("sources")
    op.execute("DROP TYPE health_status;")
    op.execute("DROP TYPE event_status;")
    op.execute("DROP TYPE severity_level;")
