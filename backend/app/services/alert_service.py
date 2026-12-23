"""Alert management and generation service."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Alert, Equipment
from app.schemas import AlertOut


def to_alert_out(alert: Alert) -> AlertOut:
    """Convert Alert ORM model to AlertOut schema with equipment metadata."""
    return AlertOut(
        id=alert.id,
        equipment_id=alert.equipment_id,
        equipment_code=alert.equipment.equipment_code if alert.equipment else None,
        equipment_name=alert.equipment.name if alert.equipment else None,
        site=alert.equipment.site if alert.equipment else None,
        severity=alert.severity,
        source=alert.source,
        title=alert.title,
        message=alert.message,
        status=alert.status,
        acknowledged_by=alert.acknowledged_by,
        acknowledged_at=alert.acknowledged_at,
        resolved_at=alert.resolved_at,
        created_at=alert.created_at,
    )


def create_alert_if_not_duplicate(
    db: Session,
    equipment: Equipment,
    severity: str,
    source: str,
    title: str,
    message: str,
) -> Alert:
    """Create an alert unless an identical active alert already exists for this equipment."""
    existing = (
        db.query(Alert)
        .filter(
            Alert.equipment_id == equipment.id,
            Alert.title == title,
            Alert.status == "Active",
        )
        .first()
    )
    if existing:
        existing.message = message
        existing.severity = severity
        db.flush()
        return existing

    alert = Alert(
        equipment_id=equipment.id,
        severity=severity,
        source=source,
        title=title,
        message=message,
        status="Active",
    )
    db.add(alert)
    db.flush()
    return alert


def acknowledge_alert(db: Session, alert: Alert, actor_email: str) -> Alert:
    """Mark an alert as Acknowledged."""
    if alert.status == "Active":
        alert.status = "Acknowledged"
        alert.acknowledged_by = actor_email
        alert.acknowledged_at = datetime.now(UTC)
        db.commit()
        db.refresh(alert)
    return alert


def resolve_alert(db: Session, alert: Alert, actor_email: str) -> Alert:
    """Mark an alert as Resolved."""
    if alert.status != "Resolved":
        if not alert.acknowledged_by:
            alert.acknowledged_by = actor_email
            alert.acknowledged_at = datetime.now(UTC)
        alert.status = "Resolved"
        alert.resolved_at = datetime.now(UTC)
        db.commit()
        db.refresh(alert)
    return alert
