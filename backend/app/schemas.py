"""Pydantic v2 request and response schemas."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# --- Auth ---
class LoginRequest(BaseModel):
    email: str
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str
    role: str
    is_active: bool


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Equipment ---
EquipmentStatus = Literal[
    "Operational",
    "Under Maintenance",
    "Needs Attention",
    "Out of Service",
]


class EquipmentBase(BaseModel):
    equipment_code: str = Field(..., min_length=2, max_length=50)
    name: str = Field(..., min_length=2, max_length=150)
    category: str = Field(..., min_length=2, max_length=80)
    manufacturer: str = Field(..., min_length=2, max_length=100)
    model: str = Field(..., min_length=1, max_length=100)
    site: str = Field(..., min_length=2, max_length=100)
    purchase_date: date
    operating_hours: float = Field(default=0.0, ge=0.0)
    status: EquipmentStatus = "Operational"
    utilization_pct: float = Field(default=75.0, ge=0.0, le=100.0)
    last_maintenance_date: date | None = None
    next_maintenance_date: date | None = None


class EquipmentCreate(EquipmentBase):
    pass


class EquipmentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=150)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    manufacturer: str | None = Field(default=None, min_length=2, max_length=100)
    model: str | None = Field(default=None, min_length=1, max_length=100)
    site: str | None = Field(default=None, min_length=2, max_length=100)
    purchase_date: date | None = None
    operating_hours: float | None = Field(default=None, ge=0.0)
    status: EquipmentStatus | None = None
    utilization_pct: float | None = Field(default=None, ge=0.0, le=100.0)
    last_maintenance_date: date | None = None
    next_maintenance_date: date | None = None


class EquipmentOut(EquipmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    health_score: float
    created_at: datetime
    updated_at: datetime


class PaginatedEquipment(BaseModel):
    items: list[EquipmentOut]
    total: int
    page: int
    page_size: int


# --- Telemetry & Health ---
class TelemetryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_id: int
    recorded_at: datetime
    engine_temp_c: float
    vibration_mms: float
    fuel_level_pct: float
    operating_hours: float
    health_score: float
    evaluation_status: str
    evaluation_notes: str
    is_simulated: bool


class ThresholdConfig(BaseModel):
    engine_temp_warning_c: float = Field(gt=0)
    engine_temp_critical_c: float = Field(gt=0)
    vibration_warning_mms: float = Field(gt=0)
    vibration_critical_mms: float = Field(gt=0)
    fuel_low_warning_pct: float = Field(ge=0, le=100)
    fuel_low_critical_pct: float = Field(ge=0, le=100)


class SimulateTelemetryRequest(BaseModel):
    anomaly_mode: Literal["normal", "warning", "critical"] | None = None


class EquipmentHealthDetail(BaseModel):
    equipment: EquipmentOut
    latest_telemetry: TelemetryOut | None
    history: list[TelemetryOut]
    thresholds: ThresholdConfig
    rule_warnings: list[str]


# --- Maintenance ---
MaintenanceStatus = Literal["Scheduled", "In Progress", "Completed", "Overdue"]
MaintenancePriority = Literal["Low", "Medium", "High", "Critical"]


class MaintenanceCreate(BaseModel):
    equipment_id: int
    maintenance_type: str = Field(..., min_length=2, max_length=80)
    description: str = Field(..., min_length=3)
    assigned_engineer: str = Field(..., min_length=2, max_length=120)
    priority: MaintenancePriority = "Medium"
    scheduled_date: date


class MaintenanceUpdate(BaseModel):
    maintenance_type: str | None = None
    description: str | None = None
    assigned_engineer: str | None = None
    priority: MaintenancePriority | None = None
    scheduled_date: date | None = None
    status: MaintenanceStatus | None = None
    completion_date: date | None = None


class MaintenanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    work_order_code: str
    equipment_id: int
    equipment_code: str | None = None
    equipment_name: str | None = None
    site: str | None = None
    maintenance_type: str
    description: str
    assigned_engineer: str
    priority: str
    scheduled_date: date
    status: str
    completion_date: date | None
    is_overdue: bool = False
    created_at: datetime


# --- Alerts ---
class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    equipment_id: int
    equipment_code: str | None = None
    equipment_name: str | None = None
    site: str | None = None
    severity: str
    source: str
    title: str
    message: str
    status: str
    acknowledged_by: str | None
    acknowledged_at: datetime | None
    resolved_at: datetime | None
    created_at: datetime


# --- Dashboard & System ---
class StatusCount(BaseModel):
    status: str
    count: int


class SiteSummary(BaseModel):
    site: str
    total: int
    operational: int
    under_maintenance: int
    needs_attention: int
    avg_health_score: float
    avg_utilization: float


class DashboardSummary(BaseModel):
    total_equipment: int
    operational_equipment: int
    under_maintenance_equipment: int
    needs_attention_equipment: int
    critical_alerts_count: int
    active_alerts_count: int
    overdue_maintenance_count: int
    avg_utilization: float
    avg_health_score: float
    status_distribution: list[StatusCount]
    site_summary: list[SiteSummary]
    recent_maintenance: list[MaintenanceOut]
    recent_alerts: list[AlertOut]


class SystemInfo(BaseModel):
    application: str
    version: str
    environment: str
    deployment_version: str
    build_sha: str
    backend_health: str
    database_status: str
    database_dialect: str
    uptime_seconds: float
