"""
Configuration management using Pydantic settings.
Loads from environment variables with validation.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    postgres_url: str = "postgresql://wallboard:wallboard@localhost:5432/wallboard"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # SentinelOne
    sentinelone_api_key: str = ""
    sentinelone_base_url: str = "https://usea1-api.sentinelone.net"

    # UniFi Cloud
    unifi_cloud_username: str = ""
    unifi_cloud_password: str = ""

    # UniFi Local
    unifi_local_host: str = ""
    unifi_local_username: str = ""
    unifi_local_password: str = ""
    unifi_local_site: str = "default"

    # Logging
    log_level: str = "INFO"

    # App
    environment: str = "development"
    debug: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
