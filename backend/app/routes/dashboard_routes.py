"""Dashboard summary and system information endpoints."""

import time
from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.config import get_settings
from app.database import check_database_health, engine, get_db
from app.models import Alert, Equipment, Maintenance, User
from app.schemas import DashboardSummary, SiteSummary, StatusCount, SystemInfo
from app.services.alert_service import to_alert_out
from app.services.maintenance_service import compute_is_overdue, to_maintenance_out

router = APIRouter(tags=["Dashboard & System"])

APP_START_TIME = time.monotonic()


@router.get("/api/dashboard/summary", response_model=DashboardSummary)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> DashboardSummary:
    """Aggregate fleet statistics, site summaries, recent alerts, and maintenance."""
    all_equipment = db.query(Equipment).all()
    total = len(all_equipment)

    status_counts: dict[str, int] = defaultdict(int)
    site_groups: dict[str, list[Equipment]] = defaultdict(list)

    for eq in all_equipment:
        status_counts[eq.status] += 1
        site_groups[eq.site].append(eq)

    avg_util = round(sum(e.utilization_pct for e in all_equipment) / total, 1) if total else 0.0
    avg_health = round(sum(e.health_score for e in all_equipment) / total, 1) if total else 0.0

    site_summary: list[SiteSummary] = []
    for site_name in sorted(site_groups.keys()):
        items = site_groups[site_name]
        cnt = len(items)
        site_summary.append(
            SiteSummary(
                site=site_name,
                total=cnt,
                operational=sum(1 for e in items if e.status == "Operational"),
                under_maintenance=sum(1 for e in items if e.status == "Under Maintenance"),
                needs_attention=sum(1 for e in items if e.status == "Needs Attention"),
                avg_health_score=round(sum(e.health_score for e in items) / cnt, 1),
                avg_utilization=round(sum(e.utilization_pct for e in items) / cnt, 1),
            )
        )

    critical_alerts = (
        db.query(Alert).filter(Alert.severity == "Critical", Alert.status != "Resolved").count()
    )
    active_alerts = db.query(Alert).filter(Alert.status == "Active").count()

    all_maintenance = (
        db.query(Maintenance)
        .options(joinedload(Maintenance.equipment))
        .order_by(Maintenance.scheduled_date.desc())
        .all()
    )
    overdue_count = sum(1 for m in all_maintenance if compute_is_overdue(m))
    recent_maintenance = [to_maintenance_out(m) for m in all_maintenance[:6]]

    recent_alerts_rows = (
        db.query(Alert)
        .options(joinedload(Alert.equipment))
        .order_by(Alert.created_at.desc())
        .limit(6)
        .all()
    )
    recent_alerts = [to_alert_out(a) for a in recent_alerts_rows]

    ordered_statuses = ["Operational", "Under Maintenance", "Needs Attention", "Out of Service"]
    status_dist = [
        StatusCount(status=s, count=status_counts.get(s, 0))
        for s in ordered_statuses
        if status_counts.get(s, 0) > 0
    ]

    return DashboardSummary(
        total_equipment=total,
        operational_equipment=status_counts.get("Operational", 0),
        under_maintenance_equipment=status_counts.get("Under Maintenance", 0),
        needs_attention_equipment=status_counts.get("Needs Attention", 0),
        critical_alerts_count=critical_alerts,
        active_alerts_count=active_alerts,
        overdue_maintenance_count=overdue_count,
        avg_utilization=avg_util,
        avg_health_score=avg_health,
        status_distribution=status_dist,
        site_summary=site_summary,
        recent_maintenance=recent_maintenance,
        recent_alerts=recent_alerts,
    )


@router.get("/api/system/info", response_model=SystemInfo)
def get_system_info() -> SystemInfo:
    """Return application version, environment, build metadata, and DB status."""
    settings = get_settings()
    db_ok = check_database_health()
    return SystemInfo(
        application=settings.app_name,
        version=settings.app_version,
        environment=settings.env_name,
        deployment_version=settings.deployment_version,
        build_sha=settings.build_sha,
        backend_health="healthy" if db_ok else "degraded",
        database_status="connected" if db_ok else "disconnected",
        database_dialect=engine.dialect.name,
        uptime_seconds=round(time.monotonic() - APP_START_TIME, 1),
    )
