"""Equipment CRUD, search, and filtering endpoints."""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.auth import get_current_user, require_roles
from app.database import get_db
from app.models import Equipment, User
from app.schemas import (
    EquipmentCreate,
    EquipmentOut,
    EquipmentUpdate,
    PaginatedEquipment,
)

router = APIRouter(prefix="/api/equipment", tags=["Equipment"])


@router.get("", response_model=PaginatedEquipment)
def list_equipment(
    search: str | None = Query(
        default=None, description="Search by code, name, model, or manufacturer"
    ),
    site: str | None = Query(default=None),
    category: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> PaginatedEquipment:
    """List equipment with optional search, site, category, and status filters."""
    query = db.query(Equipment)

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Equipment.equipment_code.ilike(term),
                Equipment.name.ilike(term),
                Equipment.manufacturer.ilike(term),
                Equipment.model.ilike(term),
            )
        )
    if site:
        query = query.filter(Equipment.site == site)
    if category:
        query = query.filter(Equipment.category == category)
    if status_filter:
        query = query.filter(Equipment.status == status_filter)

    total = query.count()
    items = (
        query.order_by(Equipment.equipment_code.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return PaginatedEquipment(
        items=[EquipmentOut.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=EquipmentOut, status_code=status.HTTP_201_CREATED)
def create_equipment(
    payload: EquipmentCreate,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager")),
) -> EquipmentOut:
    """Register a new construction equipment unit."""
    existing = (
        db.query(Equipment)
        .filter(Equipment.equipment_code == payload.equipment_code.strip())
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Equipment with code '{payload.equipment_code}' already exists",
        )
    eq = Equipment(**payload.model_dump())
    db.add(eq)
    db.commit()
    db.refresh(eq)
    return EquipmentOut.model_validate(eq)


@router.get("/{equipment_id}", response_model=EquipmentOut)
def get_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
) -> EquipmentOut:
    """Fetch a single equipment record by ID."""
    eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
    return EquipmentOut.model_validate(eq)


@router.put("/{equipment_id}", response_model=EquipmentOut)
def update_equipment(
    equipment_id: int,
    payload: EquipmentUpdate,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager", "maintenance_engineer")),
) -> EquipmentOut:
    """Update an existing equipment record."""
    eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(eq, field, value)

    db.commit()
    db.refresh(eq)
    return EquipmentOut.model_validate(eq)


@router.delete("/{equipment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_equipment(
    equipment_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "site_manager")),
) -> None:
    """Delete an equipment unit and its associated records."""
    eq = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if eq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
    db.delete(eq)
    db.commit()
