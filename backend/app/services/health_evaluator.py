"""Rule-based equipment health evaluation engine.

Note: This is a deterministic rule-based threshold evaluation system,
not a trained predictive machine-learning model.
"""

from dataclasses import dataclass

from app.config import get_settings
from app.schemas import ThresholdConfig


@dataclass
class HealthEvaluationResult:
    """Result of evaluating a single telemetry reading against configured thresholds."""

    health_score: float
    evaluation_status: str  # Healthy | Warning | Critical
    warnings: list[str]
    highest_severity: str | None  # None | Warning | Critical


class ThresholdStore:
    """In-memory configurable thresholds initialized from Settings."""

    def __init__(self) -> None:
        s = get_settings()
        self.config = ThresholdConfig(
            engine_temp_warning_c=s.engine_temp_warning_c,
            engine_temp_critical_c=s.engine_temp_critical_c,
            vibration_warning_mms=s.vibration_warning_mms,
            vibration_critical_mms=s.vibration_critical_mms,
            fuel_low_warning_pct=s.fuel_low_warning_pct,
            fuel_low_critical_pct=s.fuel_low_critical_pct,
        )

    def get(self) -> ThresholdConfig:
        return self.config

    def update(self, new_config: ThresholdConfig) -> ThresholdConfig:
        self.config = new_config
        return self.config


threshold_store = ThresholdStore()


def evaluate_equipment_health(
    engine_temp_c: float,
    vibration_mms: float,
    fuel_level_pct: float,
    operating_hours: float,
    thresholds: ThresholdConfig | None = None,
) -> HealthEvaluationResult:
    """Evaluate equipment sensor readings using deterministic rule-based thresholds."""
    cfg = thresholds or threshold_store.get()
    score = 100.0
    warnings: list[str] = []
    highest_severity: str | None = None

    # 1. Engine temperature check
    if engine_temp_c >= cfg.engine_temp_critical_c:
        score -= 35.0
        warnings.append(
            f"Critical engine temperature: {engine_temp_c:.1f}°C "
            f"(>= {cfg.engine_temp_critical_c:.1f}°C)"
        )
        highest_severity = "Critical"
    elif engine_temp_c >= cfg.engine_temp_warning_c:
        score -= 18.0
        warnings.append(
            f"Elevated engine temperature: {engine_temp_c:.1f}°C "
            f"(>= {cfg.engine_temp_warning_c:.1f}°C)"
        )
        if highest_severity is None:
            highest_severity = "Warning"

    # 2. Vibration level check
    if vibration_mms >= cfg.vibration_critical_mms:
        score -= 30.0
        warnings.append(
            f"Critical vibration level: {vibration_mms:.2f} mm/s "
            f"(>= {cfg.vibration_critical_mms:.2f} mm/s)"
        )
        highest_severity = "Critical"
    elif vibration_mms >= cfg.vibration_warning_mms:
        score -= 15.0
        warnings.append(
            f"High vibration level: {vibration_mms:.2f} mm/s "
            f"(>= {cfg.vibration_warning_mms:.2f} mm/s)"
        )
        if highest_severity is None:
            highest_severity = "Warning"

    # 3. Fuel level check
    if fuel_level_pct <= cfg.fuel_low_critical_pct:
        score -= 15.0
        warnings.append(
            f"Critically low fuel: {fuel_level_pct:.1f}% (<= {cfg.fuel_low_critical_pct:.1f}%)"
        )
        if highest_severity != "Critical":
            highest_severity = "Critical"
    elif fuel_level_pct <= cfg.fuel_low_warning_pct:
        score -= 8.0
        warnings.append(
            f"Low fuel level: {fuel_level_pct:.1f}% (<= {cfg.fuel_low_warning_pct:.1f}%)"
        )
        if highest_severity is None:
            highest_severity = "Warning"

    # 4. High cumulative operating hours wear factor
    if operating_hours > 6000:
        score -= 8.0
    elif operating_hours > 3500:
        score -= 4.0

    score = max(0.0, min(100.0, round(score, 1)))

    if highest_severity == "Critical" or score < 55.0:
        eval_status = "Critical"
    elif highest_severity == "Warning" or score < 80.0:
        eval_status = "Warning"
    else:
        eval_status = "Healthy"

    return HealthEvaluationResult(
        health_score=score,
        evaluation_status=eval_status,
        warnings=warnings,
        highest_severity=highest_severity,
    )
