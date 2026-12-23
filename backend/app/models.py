"""SQLAlchemy ORM models for EquipPulse."""

from datetime import UTC, date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(UTC)


class User(Base):
    """Application user with hashed password and role."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="viewer")
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Equipment(Base):
    """Construction equipment asset tracked in EquipPulse."""

    __tablename__ = "equipment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    equipment_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    manufacturer: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    site: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    operating_hours: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(
        String(40), nullable=False, default="Operational", index=True
    )
    health_score: Mapped[float] = mapped_column(Float, nullable=False, default=95.0)
    utilization_pct: Mapped[float] = mapped_column(Float, nullable=False, default=75.0)
    last_maintenance_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    next_maintenance_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    telemetry_readings: Mapped[list["Telemetry"]] = relationship(
        back_populates="equipment", cascade="all, delete-orphan"
    )
    maintenance_records: Mapped[list["Maintenance"]] = relationship(
        back_populates="equipment", cascade="all, delete-orphan"
    )
    alerts: Mapped[list["Alert"]] = relationship(
        back_populates="equipment", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("ix_equipment_site_status", "site", "status"),)


class Telemetry(Base):
    """Simulated IoT sensor reading for an equipment unit."""

    __tablename__ = "telemetry"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    equipment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )
    engine_temp_c: Mapped[float] = mapped_column(Float, nullable=False)
    vibration_mms: Mapped[float] = mapped_column(Float, nullable=False)
    fuel_level_pct: Mapped[float] = mapped_column(Float, nullable=False)
    operating_hours: Mapped[float] = mapped_column(Float, nullable=False)
    health_score: Mapped[float] = mapped_column(Float, nullable=False)
    evaluation_status: Mapped[str] = mapped_column(String(40), nullable=False)
    evaluation_notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    equipment: Mapped["Equipment"] = relationship(back_populates="telemetry_readings")

    __table_args__ = (Index("ix_telemetry_equip_time", "equipment_id", "recorded_at"),)


class Maintenance(Base):
    """Maintenance work order for an equipment unit."""

    __tablename__ = "maintenance"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    work_order_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    equipment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    maintenance_type: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    assigned_engineer: Mapped[str] = mapped_column(String(120), nullable=False)
    priority: Mapped[str] = mapped_column(String(30), nullable=False, default="Medium")
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Scheduled", index=True)
    completion_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    equipment: Mapped["Equipment"] = relationship(back_populates="maintenance_records")


class Alert(Base):
    """Equipment health or maintenance alert."""

    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    equipment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    severity: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="Telemetry")
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Active", index=True)
    acknowledged_by: Mapped[str | None] = mapped_column(String(150), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False, index=True
    )

    equipment: Mapped["Equipment"] = relationship(back_populates="alerts")

    __table_args__ = (Index("ix_alerts_severity_status", "severity", "status"),)
