"""
SOC Wallboard Backend - FastAPI Application
Combines SentinelOne security data and UniFi network data into unified wallboard.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.logging_config import setup_logging
from app.routers import health, integrations, wallboard, sync, stream
from app.scheduler import initialize_scheduler, shutdown_scheduler

setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    logger.info("Starting SOC Wallboard backend")
    await init_db()
    await initialize_scheduler()
    yield
    await shutdown_scheduler()
    logger.info("Shutting down SOC Wallboard backend")


app = FastAPI(
    title="SOC Wallboard API",
    description="Real-time operational dashboard combining SentinelOne and UniFi data",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["health"])
app.include_router(integrations.router, prefix="/api", tags=["integrations"])
app.include_router(wallboard.router, prefix="/api/wallboard", tags=["wallboard"])
app.include_router(sync.router, prefix="/api/sync", tags=["sync"])
app.include_router(stream.router, prefix="/api/stream", tags=["stream"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "SOC Wallboard API",
        "version": "0.1.0",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )
