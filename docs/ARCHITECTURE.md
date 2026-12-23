# EquipPulse Architecture

EquipPulse follows a **modular monolithic** architecture designed for clarity, fast local development on Windows 11, and reliable container-based deployment.

## Component Diagram

```mermaid
flowchart TB
    subgraph Client
        B[Web Browser]
    end

    subgraph FrontendContainer["Frontend Container (nginx:1.27-alpine :8080)"]
        SPA[React + Vite + Tailwind + Recharts]
        NX[Nginx Static Server & Reverse Proxy]
    end

    subgraph BackendContainer["Backend Container (python:3.11-slim :8000)"]
        API[FastAPI REST API + Swagger]
        AUTH[JWT + PBKDF2-SHA256 Auth]
        EVAL[Rule-Based Health Evaluator]
        SIM[Simulated Telemetry Generator]
        MAINT[Maintenance & Overdue Service]
        ALERT[Alert Management Service]
        PROM[Prometheus /metrics & /health]
    end

    subgraph Storage["Docker Volume (equippulse_data)"]
        SQLITE[(SQLite DB /app/data/equippulse.db)]
    end

    B -->|HTTP :8080| NX
    NX --> SPA
    NX -->|/api/*| API
    API --> AUTH
    API --> EVAL
    API --> SIM
    API --> MAINT
    API --> ALERT
    API --> PROM
    AUTH --> SQLITE
    EVAL --> SQLITE
    SIM --> SQLITE
    MAINT --> SQLITE
    ALERT --> SQLITE
```

## Database Schema

- `users`: Demonstration user accounts with PBKDF2-HMAC-SHA256 hashed passwords and roles.
- `equipment`: 30+ construction assets with site, category, operating hours, status, health score, and maintenance dates.
- `telemetry`: Simulated sensor readings (`engine_temp_c`, `vibration_mms`, `fuel_level_pct`, `operating_hours`, `health_score`, `evaluation_status`).
- `maintenance`: Work orders with priority, assigned engineer, scheduled date, status, and completion date.
- `alerts`: Critical, Warning, and Info alerts with lifecycle (`Active` -> `Acknowledged` -> `Resolved`).

## Rule-Based Health Evaluation

The health evaluation engine (`backend/app/services/health_evaluator.py`) is a deterministic rule-based threshold system (not a trained ML model). Default thresholds can be configured via environment variables or updated at runtime via `/api/health-monitoring/thresholds`.
