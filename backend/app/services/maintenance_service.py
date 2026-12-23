"""Maintenance work order management and overdue detection."""

from datetime import date

from sqlalchemy.orm import Session

from app.models import Equipment, Maintenance
from app.schemas import MaintenanceOut
from app.services.alert_service import create_alert_if_not_duplicate


def compute_is_overdue(record: Maintenance, today: date | None = None) -> bool:
    """Return True if a non-completed work order is past its scheduled date."""
    ref = today or date.today()
    return record.status != "Completed" and record.scheduled_date < ref


def to_maintenance_out(record: Maintenance) -> MaintenanceOut:
    """Convert Maintenance ORM model to MaintenanceOut schema."""
    overdue = compute_is_overdue(record)
    display_status = "Overdue" if overdue and record.status == "Scheduled" else record.status
    return MaintenanceOut(
        id=record.id,
        work_order_code=record.work_order_code,
        equipment_id=record.equipment_id,
        equipment_code=record.equipment.equipment_code if record.equipment else None,
        equipment_name=record.equipment.name if record.equipment else None,
        site=record.equipment.site if record.equipment else None,
        maintenance_type=record.maintenance_type,
        description=record.description,
        assigned_engineer=record.assigned_engineer,
        priority=record.priority,
        scheduled_date=record.scheduled_date,
        status=display_status,
        completion_date=record.completion_date,
        is_overdue=overdue,
        created_at=record.created_at,
    )


def generate_next_work_order_code(db: Session) -> str:
    """Generate a sequential work order code like WO-2026-0031."""
    count = db.query(Maintenance).count()
    return f"WO-2026-{count + 101:04d}"


def complete_work_order(db: Session, record: Maintenance) -> Maintenance:
    """Mark a maintenance work order as completed and update equipment dates."""
    today = date.today()
    record.status = "Completed"
    record.completion_date = today

    equipment = db.query(Equipment).filter(Equipment.id == record.equipment_id).first()
    if equipment:
        equipment.last_maintenance_date = today
        if equipment.status == "Under Maintenance":
            equipment.status = "Operational"

    db.commit()
    db.refresh(record)
    return record


def sync_overdue_maintenance_alerts(db: Session) -> int:
    """Create warning alerts for overdue maintenance work orders."""
    today = date.today()
    overdue_orders = (
        db.query(Maintenance)
        .filter(Maintenance.status != "Completed", Maintenance.scheduled_date < today)
        .all()
    )
    created = 0
    for wo in overdue_orders:
        if wo.equipment:
            create_alert_if_not_duplicate(
                db=db,
                equipment=wo.equipment,
                severity="Warning",
                source="Maintenance",
                title=f"Overdue Maintenance ({wo.work_order_code})",
                message=(
                    f"{wo.maintenance_type} scheduled for {wo.scheduled_date.isoformat()} "
                    f"is overdue. Assigned to {wo.assigned_engineer}."
                ),
            )
            created += 1
    db.commit()
    return created
