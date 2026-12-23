"""Maintenance work order management endpoints."""

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Equipment, Maintenance, User
from app.schemas import MaintenanceCreate, MaintenanceOut, MaintenanceUpdate
from app.services.maintenance_service import (
    complete_work_order,
    generate_next_work_order_code,
    to_maintenance_out,
)

router = APIRouter(prefix="/api/maintenance", tags=["Maintenance"])


@router.get("", response_model=list[MaintenanceOut])
def list_maintenance(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    equipment_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> list[MaintenanceOut]:
    """List maintenance work orders with optional status, priority, and equipment filters."""
    query = db.query(Maintenance).options(joinedload(Maintenance.equipment))
    if equipment_id is not None:
        query = query.filter(Maintenance.equipment_id == equipment_id)
    if priority:
        query = query.filter(Maintenance.priority == priority)

    records = query.order_by(Maintenance.scheduled_date.asc()).all()
    results = [to_maintenance_out(r) for r in records]
    if status_filter:
        results = [r for r in results if r.status == status_filter]
    return results


@router.post("", response_model=MaintenanceOut, status_code=status.HTTP_201_CREATED)
def create_maintenance(
    payload: MaintenanceCreate,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager", "maintenance_engineer")),
) -> MaintenanceOut:
    """Create a new maintenance work order."""
    eq = db.query(Equipment).filter(Equipment.id == payload.equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")

    wo = Maintenance(
        work_order_code=generate_next_work_order_code(db),
        equipment_id=payload.equipment_id,
        maintenance_type=payload.maintenance_type,
        description=payload.description,
        assigned_engineer=payload.assigned_engineer,
        priority=payload.priority,
        scheduled_date=payload.scheduled_date,
        status="Scheduled",
    )
    db.add(wo)
    db.commit()
    db.refresh(wo)
    return to_maintenance_out(wo)


@router.put("/{work_order_id}", response_model=MaintenanceOut)
def update_maintenance(
    work_order_id: int,
    payload: MaintenanceUpdate,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager", "maintenance_engineer")),
) -> MaintenanceOut:
    """Update a maintenance work order."""
    wo = (
        db.query(Maintenance)
        .options(joinedload(Maintenance.equipment))
        .filter(Maintenance.id == work_order_id)
        .first()
    )
    if wo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(wo, field, value)

    if wo.status == "In Progress" and wo.equipment and wo.equipment.status == "Operational":
        wo.equipment.status = "Under Maintenance"
    if wo.status == "Completed" and wo.completion_date is None:
        wo.completion_date = date.today()

    db.commit()
    db.refresh(wo)
    return to_maintenance_out(wo)


@router.post("/{work_order_id}/complete", response_model=MaintenanceOut)
def complete_maintenance(
    work_order_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager", "maintenance_engineer")),
) -> MaintenanceOut:
    """Mark a maintenance work order as completed."""
    wo = (
        db.query(Maintenance)
        .options(joinedload(Maintenance.equipment))
        .filter(Maintenance.id == work_order_id)
        .first()
    )
    if wo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Work order not found")

    completed = complete_work_order(db, wo)
    return to_maintenance_out(completed)
