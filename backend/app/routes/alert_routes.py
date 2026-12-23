"""Alert listing, filtering, acknowledgement, and resolution endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.database import get_db
from app.models import Alert, User
from app.schemas import AlertOut
from app.services.alert_service import acknowledge_alert, resolve_alert, to_alert_out

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("", response_model=list[AlertOut])
def list_alerts(
    severity: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> list[AlertOut]:
    """List alerts with optional severity and status filtering."""
    query = db.query(Alert).options(joinedload(Alert.equipment))
    if severity:
        query = query.filter(Alert.severity == severity)
    if status_filter:
        query = query.filter(Alert.status == status_filter)

    alerts = query.order_by(Alert.created_at.desc()).all()
    return [to_alert_out(a) for a in alerts]


@router.post("/{alert_id}/acknowledge", response_model=AlertOut)
def acknowledge(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AlertOut:
    """Acknowledge an active alert."""
    alert = (
        db.query(Alert).options(joinedload(Alert.equipment)).filter(Alert.id == alert_id).first()
    )
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    updated = acknowledge_alert(db, alert, current_user.email)
    return to_alert_out(updated)


@router.post("/{alert_id}/resolve", response_model=AlertOut)
def resolve(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AlertOut:
    """Resolve an active or acknowledged alert."""
    alert = (
        db.query(Alert).options(joinedload(Alert.equipment)).filter(Alert.id == alert_id).first()
    )
    if alert is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    updated = resolve_alert(db, alert, current_user.email)
    return to_alert_out(updated)
