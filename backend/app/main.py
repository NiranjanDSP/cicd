"""EquipPulse FastAPI Application Entrypoint."""

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

from app.config import get_settings
from app.database import Base, SessionLocal, check_database_health, engine
from app.routes import (
    alert_routes,
    auth_routes,
    dashboard_routes,
    equipment_routes,
    health_routes,
    maintenance_routes,
)
from app.seed import seed_database

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s",
)
logger = logging.getLogger("equippulse")

REQUEST_COUNT = Counter(
    "equippulse_http_requests_total",
    "Total HTTP requests processed",
    ["method", "path", "status"],
)
REQUEST_LATENCY = Histogram(
    "equippulse_http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables and seed demonstration data on startup."""
    logger.info("Initializing EquipPulse database schema and demonstration data...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    logger.info("EquipPulse backend startup complete.")
    yield


settings = get_settings()

app = FastAPI(
    title="EquipPulse API",
    description=(
        "Construction Equipment Monitoring and Predictive Maintenance Platform API. "
        "Note: Demonstration authentication and rule-based telemetry evaluation."
    ),
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def metrics_and_logging_middleware(request: Request, call_next):
    """Record structured request logs and Prometheus latency/count metrics."""
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start
    path = request.url.path
    REQUEST_COUNT.labels(
        method=request.method,
        path=path,
        status=str(response.status_code),
    ).inc()
    REQUEST_LATENCY.labels(method=request.method, path=path).observe(duration)
    if path not in ("/health", "/metrics"):
        logger.info(
            "method=%s path=%s status=%s duration_ms=%.2f",
            request.method,
            path,
            response.status_code,
            duration * 1000,
        )
    return response


@app.get("/health", tags=["Monitoring"])
def health_check() -> dict:
    """Application and database health check endpoint."""
    db_ok = check_database_health()
    return {
        "status": "healthy" if db_ok else "unhealthy",
        "database": "connected" if db_ok else "disconnected",
        "version": settings.app_version,
        "environment": settings.env_name,
    }


@app.get("/metrics", tags=["Monitoring"])
def prometheus_metrics() -> Response:
    """Expose Prometheus-compatible metrics."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


app.include_router(auth_routes.router)
app.include_router(equipment_routes.router)
app.include_router(health_routes.router)
app.include_router(maintenance_routes.router)
app.include_router(alert_routes.router)
app.include_router(dashboard_routes.router)
