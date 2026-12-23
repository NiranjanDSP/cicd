# EquipPulse — Construction Equipment Monitoring & Predictive Maintenance Platform

EquipPulse is an enterprise-style, modular monolithic web application for monitoring construction equipment availability, operating hours, simulated IoT telemetry, rule-based equipment health, maintenance work orders, and operational alerts across multiple project sites (Chennai, Coimbatore, Bengaluru).

> **Disclaimer:** This is an independent demonstration application inspired by the operational needs of large engineering and construction organizations. It is not affiliated with any specific corporation. All demonstration credentials and simulated sensor readings are for evaluation purposes only.

---

## Key Features

- **Role-Based Authentication:** JWT-based login with PBKDF2-HMAC-SHA256 password hashing and 3 demonstration roles (`admin`, `site_manager`, `maintenance_engineer`).
- **Operations Dashboard:** Real-time fleet KPIs, equipment status distribution chart, site-wise utilization & health comparison chart, recent maintenance activities, and active alerts.
- **Equipment Fleet Management:** Full CRUD, search, and filtering by site, category, and status across 30 seeded construction assets (Excavators, Cranes, Generators, Bulldozers, Loaders, Concrete Mixers).
- **Health Monitoring & Simulated Telemetry:** Rule-based health evaluation engine with configurable thresholds (engine temperature, vibration, fuel level, operating hours) and manual/auto-streamed telemetry simulation without physical IoT hardware.
- **Maintenance Management:** Work order scheduling, engineer assignment, priority tracking, completion workflow, and automatic overdue detection.
- **Alerts & Notifications:** Critical, Warning, and Info alerts generated from telemetry threshold breaches and overdue maintenance, with Acknowledge and Resolve workflows.
- **Observability:** `/health`, `/metrics` (Prometheus-compatible), structured request logging, `/api/system/info`, and an optional Prometheus + Grafana Docker Compose profile.

---

## Architecture Overview

```mermaid
flowchart LR
    U[Browser / Operations Manager] -->|HTTP :8080| N[Nginx Reverse Proxy + React SPA]
    N -->|/api/*, /health, /metrics| F[FastAPI Modular Monolith :8000]
    F --> S[Business Services: Health Evaluator, Telemetry Sim, Maintenance, Alerts]
    S --> DB[(SQLite / PostgreSQL via SQLAlchemy)]
    P[Prometheus :9090] -->|Scrape /metrics| F
    G[Grafana :3000] --> P
```

---

## Technology Stack

- **Frontend:** React 18, Vite, Tailwind CSS, Recharts, React Router, Axios, Lucide React
- **Backend:** Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Uvicorn, PyJWT, Prometheus Client
- **Database:** SQLite (persisted via Docker volume `equippulse_data`, SQLAlchemy-ready for PostgreSQL)
- **Testing & Quality:** Pytest, HTTPX, Vitest, React Testing Library, Ruff, ESLint
- **DevOps & Security:** Docker, Docker Compose, GitHub Actions (CI/CD), GHCR, Trivy, `pip-audit`, `npm audit`

---

## Demonstration Credentials

> **Security Notice:** These credentials are for local and staging demonstration only. Change all passwords and set a strong `SECRET_KEY` before any production deployment.

| Role | Email | Password |
| :--- | :--- | :--- |
| Admin | `admin@equippulse.demo` | `Admin@123` |
| Site Manager | `manager@equippulse.demo` | `Manager@123` |
| Maintenance Engineer | `engineer@equippulse.demo` | `Engineer@123` |

---

## Quick Start (Windows 11 — Docker Compose)

Ensure **Docker Desktop** is running with **Linux containers** enabled.

```powershell
# Start the full stack (Frontend :8080, Backend :8000)
.\start.ps1

# Or manually:
docker compose up -d --build

# Verify health and endpoints
.\verify.ps1

# Optional: start with Prometheus (:9090) and Grafana (:3000)
docker compose --profile monitoring up -d --build

# Stop containers (preserves SQLite volume)
.\stop.ps1
```

### Application URLs
- **Frontend UI:** http://localhost:8080
- **Backend API:** http://localhost:8000
- **Swagger UI:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Prometheus Metrics:** http://localhost:8000/metrics

---

## Local Development (Without Docker)

### Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

### Frontend
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

---

## Testing & Linting

```powershell
# Backend lint & tests
cd backend
.\.venv\Scripts\ruff.exe check app tests
.\.venv\Scripts\pytest.exe -v

# Frontend lint, tests & build
cd ..\frontend
npm.cmd run lint
npm.cmd test
npm.cmd run build
```

---

## Documentation Index

- [Architecture Guide](docs/ARCHITECTURE.md)
- [CI/CD Workflow Guide](docs/CICD_WORKFLOW.md)
- [Deployment & Rollback Guide](docs/DEPLOYMENT.md)
- [10-Minute Live Demonstration Script](docs/LIVE_DEMO.md)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
