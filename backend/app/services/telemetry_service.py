"""Simulated IoT telemetry generator and health evaluation integration."""

import random
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models import Equipment, Telemetry
from app.services.alert_service import create_alert_if_not_duplicate
from app.services.health_evaluator import evaluate_equipment_health


def generate_simulated_reading(
    db: Session,
    equipment: Equipment,
    anomaly_mode: str | None = None,
) -> Telemetry:
    """Generate a simulated telemetry reading for an equipment unit and evaluate health.

    anomaly_mode:
      - None: uses equipment's current status to bias realistic readings
      - "normal": forces healthy operating ranges
      - "warning": forces warning-level threshold breach
      - "critical": forces critical-level threshold breach
    """
    mode = anomaly_mode
    if mode is None:
        if equipment.status == "Needs Attention":
            mode = random.choice(["warning", "critical"])
        elif equipment.status == "Under Maintenance":
            mode = "normal"
        else:
            mode = random.choices(["normal", "warning", "critical"], weights=[0.82, 0.14, 0.04])[0]

    if mode == "critical":
        engine_temp = round(random.uniform(108.5, 118.0), 1)
        vibration = round(random.uniform(11.2, 14.5), 2)
        fuel_level = round(random.uniform(6.0, 18.0), 1)
    elif mode == "warning":
        engine_temp = round(random.uniform(95.5, 105.0), 1)
        vibration = round(random.uniform(7.2, 10.2), 2)
        fuel_level = round(random.uniform(14.0, 28.0), 1)
    else:
        engine_temp = round(random.uniform(72.0, 91.0), 1)
        vibration = round(random.uniform(1.8, 5.8), 2)
        fuel_level = round(random.uniform(35.0, 96.0), 1)

    hours_increment = round(random.uniform(0.5, 3.0), 1)
    new_hours = round(equipment.operating_hours + hours_increment, 1)

    evaluation = evaluate_equipment_health(
        engine_temp_c=engine_temp,
        vibration_mms=vibration,
        fuel_level_pct=fuel_level,
        operating_hours=new_hours,
    )

    reading = Telemetry(
        equipment_id=equipment.id,
        recorded_at=datetime.now(UTC),
        engine_temp_c=engine_temp,
        vibration_mms=vibration,
        fuel_level_pct=fuel_level,
        operating_hours=new_hours,
        health_score=evaluation.health_score,
        evaluation_status=evaluation.evaluation_status,
        evaluation_notes="; ".join(evaluation.warnings)
        if evaluation.warnings
        else "All parameters within normal thresholds.",
        is_simulated=True,
    )
    db.add(reading)

    equipment.operating_hours = new_hours
    equipment.health_score = evaluation.health_score
    if evaluation.evaluation_status == "Critical" and equipment.status == "Operational":
        equipment.status = "Needs Attention"

    # Generate alerts when thresholds are crossed
    if evaluation.highest_severity in ("Warning", "Critical"):
        severity = evaluation.highest_severity
        create_alert_if_not_duplicate(
            db=db,
            equipment=equipment,
            severity=severity,
            source="Telemetry",
            title=f"{severity} Telemetry Threshold Breach ({equipment.equipment_code})",
            message="; ".join(evaluation.warnings),
        )

    db.commit()
    db.refresh(reading)
    return reading
