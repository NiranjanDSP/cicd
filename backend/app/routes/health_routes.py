"""Equipment health monitoring and simulated telemetry endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Equipment, Telemetry, User
from app.schemas import (
    EquipmentHealthDetail,
    EquipmentOut,
    SimulateTelemetryRequest,
    TelemetryOut,
    ThresholdConfig,
)
from app.services.health_evaluator import evaluate_equipment_health, threshold_store
from app.services.telemetry_service import generate_simulated_reading

router = APIRouter(tags=["Health & Telemetry"])


@router.get("/api/health-monitoring/thresholds", response_model=ThresholdConfig)
def get_thresholds(_user: User = Depends(get_current_user)) -> ThresholdConfig:
    """Return current configurable rule-based health thresholds."""
    return threshold_store.get()


@router.put("/api/health-monitoring/thresholds", response_model=ThresholdConfig)
def update_thresholds(
    payload: ThresholdConfig,
    _user: User = Depends(require_roles("admin", "maintenance_engineer")),
) -> ThresholdConfig:
    """Update configurable rule-based health thresholds."""
    return threshold_store.update(payload)


@router.get("/api/health-monitoring/{equipment_id}", response_model=EquipmentHealthDetail)
def get_equipment_health(
    equipment_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> EquipmentHealthDetail:
    """Return equipment details, latest simulated telemetry, history, and rule evaluations."""
    eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")

    history = (
        db.query(Telemetry)
        .filter(Telemetry.equipment_id == equipment_id)
        .order_by(Telemetry.recorded_at.desc())
        .limit(24)
        .all()
    )
    # Reverse to chronological order for charts
    history_chrono = list(reversed(history))
    latest = history[0] if history else None

    warnings: list[str] = []
    if latest:
        eval_res = evaluate_equipment_health(
            engine_temp_c=latest.engine_temp_c,
            vibration_mms=latest.vibration_mms,
            fuel_level_pct=latest.fuel_level_pct,
            operating_hours=latest.operating_hours,
        )
        warnings = eval_res.warnings

    return EquipmentHealthDetail(
        equipment=EquipmentOut.model_validate(eq),
        latest_telemetry=TelemetryOut.model_validate(latest) if latest else None,
        history=[TelemetryOut.model_validate(item) for item in history_chrono],
        thresholds=threshold_store.get(),
        rule_warnings=warnings,
    )


@router.post("/api/telemetry/simulate/{equipment_id}", response_model=TelemetryOut)
def simulate_equipment_telemetry(
    equipment_id: int,
    payload: SimulateTelemetryRequest | None = None,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> TelemetryOut:
    """Manually trigger a simulated IoT telemetry reading for a single equipment unit."""
    eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")

    mode = payload.anomaly_mode if payload else None
    reading = generate_simulated_reading(db, eq, anomaly_mode=mode)
    return TelemetryOut.model_validate(reading)


@router.post("/api/telemetry/simulate-all")
def simulate_fleet_telemetry(
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> dict:
    """Trigger simulated telemetry readings across all active equipment units."""
    units = db.query(Equipment).filter(Equipment.status != "Out of Service").all()
    for eq in units:
        generate_simulated_reading(db, eq)
    return {"simulated_count": len(units), "message": f"Generated telemetry for {len(units)} units"}
