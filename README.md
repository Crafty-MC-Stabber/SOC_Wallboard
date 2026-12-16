# SOC Wallboard

Production-grade Security Operations Center (SOC) wallboard combining **SentinelOne** (security incidents) and **UniFi** (network health) into a unified, real-time operational dashboard.

## Quick Start

### Prerequisites
- Python 3.12+
- PostgreSQL
- Redis
- Node.js 20+ (for frontend)

### Local Development (Docker)

```bash
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- Redis (port 6379)
- Backend API (port 8000)
- Frontend dashboard (port 3000)

### Manual Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python -m uvicorn app.main:app --reload
```

API will be available at `http://localhost:8000/docs`

## Architecture

```
SOC_Wallboard/
├── backend/              # FastAPI + collectors
│   ├── app/
│   │   ├── collectors/   # SentinelOne, UniFi adapters
│   │   ├── routers/      # API endpoints
│   │   ├── config.py     # Settings management
│   │   ├── database.py   # DB initialization
│   │   ├── logging_config.py
│   │   ├── main.py       # FastAPI app
│   │   └── schemas.py    # Pydantic models
│   ├── tests/
│   ├── requirements.txt
│   └── pyproject.toml
├── frontend/             # React + Vite (coming soon)
├── infra/                # Docker configs
└── docs/                 # Architecture, field mapping, API
```

## Core Endpoints

- **GET /health** - Service health status
- **GET /api/integrations** - Active collectors + status
- **GET /api/wallboard/summary** - Critical incidents, offline devices, stats
- **GET /api/wallboard/sites** - Site health table
- **GET /api/wallboard/events** - Recent events (paginated, filterable)
- **GET /api/wallboard/assets/attention** - Critical/offline devices
- **POST /api/sync/all** - Trigger manual sync
- **GET /api/stream/events** - SSE stream of live events

## Configuration

Copy `.env.example` to `.env` and configure:

```bash
# Database
POSTGRES_URL=postgresql://user:pass@localhost:5432/wallboard

# SentinelOne
SENTINELONE_API_KEY=your_key
SENTINELONE_BASE_URL=https://usea1-api.sentinelone.net

# UniFi Cloud
UNIFI_CLOUD_USERNAME=your_username
UNIFI_CLOUD_PASSWORD=your_password

# UniFi Local
UNIFI_LOCAL_HOST=192.168.1.1
UNIFI_LOCAL_USERNAME=admin
UNIFI_LOCAL_PASSWORD=password
```

## Phase 1 - Completed ✅

- [x] FastAPI backend structure with async support
- [x] SQLAlchemy ORM with PostgreSQL
- [x] Pydantic schemas for validation
- [x] Environment configuration system (no hardcoded secrets)
- [x] Structured logging with secret redaction
- [x] Collector adapter pattern (abstract base class)
- [x] Mock implementations:
  - [x] SentinelOne collector
  - [x] UniFi Cloud collector
  - [x] UniFi Local collector
- [x] Core API endpoints (health, integrations, wallboard, sync, stream)

## Next Steps (Phase 2-5)

- Phase 2: Database models, normalization layer, scheduler
- Phase 3: Real API endpoints with database backing
- Phase 4: React frontend dashboard
- Phase 5: Testing, Docker, documentation

## Testing

```bash
cd backend
pytest -v
```

## Development

The backend is set up with:
- **Hot reload** via Uvicorn
- **Type hints** throughout (Python 3.12+)
- **Async/await** for non-blocking operations
- **Structured logging** with secret redaction
- **Pydantic validation** on all inputs/outputs

## Contributing

1. Create a feature branch
2. Make your changes
3. Write tests (target >80% coverage)
4. Submit PR

## License

(Add your license here)
