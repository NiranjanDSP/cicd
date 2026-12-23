"""Unit tests for the rule-based equipment health evaluation engine."""

import os

from app.schemas import ThresholdConfig
from app.services.health_evaluator import evaluate_equipment_health


def test_healthy_equipment_evaluation():
    result = evaluate_equipment_health(
        engine_temp_c=82.0,
        vibration_mms=3.5,
        fuel_level_pct=70.0,
        operating_hours=1200.0,
    )
    assert result.evaluation_status == "Healthy"
    assert result.health_score == 100.0
    assert result.warnings == []
    assert result.highest_severity is None


def test_warning_thresholds():
    result = evaluate_equipment_health(
        engine_temp_c=98.0,
        vibration_mms=7.5,
        fuel_level_pct=18.0,
        operating_hours=2000.0,
    )
    assert result.evaluation_status in ("Warning", "Critical")
    assert result.highest_severity == "Warning"
    assert len(result.warnings) == 3
    assert result.health_score < 80.0


def test_critical_thresholds():
    result = evaluate_equipment_health(
        engine_temp_c=112.0,
        vibration_mms=12.0,
        fuel_level_pct=8.0,
        operating_hours=4000.0,
    )
    assert result.evaluation_status == "Critical"
    assert result.highest_severity == "Critical"
    assert result.health_score <= 20.0
    assert any("Critical engine temperature" in w for w in result.warnings)


def test_custom_thresholds_override():
    custom = ThresholdConfig(
        engine_temp_warning_c=80.0,
        engine_temp_critical_c=90.0,
        vibration_warning_mms=5.0,
        vibration_critical_mms=8.0,
        fuel_low_warning_pct=25.0,
        fuel_low_critical_pct=10.0,
    )
    result = evaluate_equipment_health(
        engine_temp_c=92.0,
        vibration_mms=4.0,
        fuel_level_pct=60.0,
        operating_hours=500.0,
        thresholds=custom,
    )
    assert result.evaluation_status == "Critical"
    assert result.highest_severity == "Critical"


def test_controlled_demo_failure_gate():
    """Supports Demonstration Scenario 2 when EQUIPPULSE_DEMO_FAIL_TEST=1."""
    if os.getenv("EQUIPPULSE_DEMO_FAIL_TEST") == "1":
        raise AssertionError("Intentional CI failure triggered for live demonstration")
    assert True
