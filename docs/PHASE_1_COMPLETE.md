# SOC Wallboard - Implementation Plan

## Phase 1 - Backend Foundation ✅ COMPLETED

### Completed Tasks:
1. ✅ FastAPI application structure
   - Main app with lifespan context manager
   - Modular routers for clean separation
   - CORS middleware for frontend integration

2. ✅ Configuration system
   - Pydantic settings with env var loading
   - `.env.example` with all required variables
   - No hardcoded secrets anywhere

3. ✅ Structured logging
   - Custom formatter with secret redaction
   - Sensitive data pattern matching (API keys, tokens, passwords)
   - Configurable log levels

4. ✅ Database foundation
   - SQLAlchemy async ORM integration
   - PostgreSQL async driver setup
   - Base model class for all entities

5. ✅ Pydantic schemas
   - Enums: SeverityLevel, EventStatus, HealthStatus
   - Normalized output models: Site, Asset, Event, Metric
   - API response schemas: WallboardSummary, HealthCheck

6. ✅ Collector adapter pattern
   - Abstract BaseCollector interface
   - Methods: healthcheck, fetch_summary, fetch_assets, fetch_events, fetch_metrics
   - Mock implementations for all 3 vendors:
     - SentinelOne (threats, incidents)
     - UniFi Cloud (cloud sites, devices)
     - UniFi Local (self-hosted controller)

7. ✅ Core API endpoints
   - GET /health - Service status
   - GET /api/integrations - Collector health
   - GET /api/wallboard/summary - Aggregated stats
   - GET /api/wallboard/sites - Site health
   - GET /api/wallboard/events - Event list
   - GET /api/wallboard/assets/attention - Critical devices
   - POST /api/sync/all - Manual sync trigger
   - GET /api/stream/events - SSE streaming

### Project Structure Created:
```
SOC_Wallboard/
├── backend/
│   ├── app/
│   │   ├── collectors/
│   │   │   ├── base.py
│   │   │   ├── sentinelone.py
│   │   │   ├── unifi_cloud.py
│   │   │   └── unifi_local.py
│   │   ├── routers/
│   │   │   ├── health.py
│   │   │   ├── integrations.py
│   │   │   ├── wallboard.py
│   │   │   ├── sync.py
│   │   │   └── stream.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── logging_config.py
│   │   ├── main.py
│   │   └── schemas.py
│   ├── tests/
│   ├── .env.example
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/ (placeholder)
├── infra/
│   └── Dockerfile.backend
├── docker-compose.yml
├── README.md
└── docs/ (placeholder)
```

## Phase 2 - Database Models & Normalization

### Planned:
1. SQLAlchemy models:
   - Source (vendor integrations)
   - Site (UniFi sites, locations)
   - Asset (endpoints, gateways, switches, APs)
   - Event (threats, outages, alerts)
   - Metric (time-series data)
   - WallboardState (cached UI state)

2. Alembic migrations
   - Initial schema
   - Indexes for performance

3. Normalization layer
   - SentinelOne → normalized models
   - UniFi Cloud → normalized models
   - UniFi Local → normalized models
   - Field mapping documentation

4. APScheduler setup
   - Configurable polling intervals
   - Background sync jobs
   - Error handling & retry logic

## Verification

To verify Phase 1 is working:

```bash
cd backend
python -m uvicorn app.main:app --reload
```

Then visit:
- http://localhost:8000/docs - Interactive API docs
- http://localhost:8000/health - Health check
- http://localhost:8000/api/integrations - Collector status
- http://localhost:8000/api/wallboard/summary - Mock data

All endpoints should return mock data successfully.
