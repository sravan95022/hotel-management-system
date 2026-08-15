from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/guests", tags=["Guests"])


@router.post("", response_model=schemas.GuestOut, status_code=201)
def add_guest(guest: schemas.GuestCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Guest).filter(models.Guest.email == guest.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="A guest with this email already exists")
    db_guest = models.Guest(**guest.model_dump())
    db.add(db_guest)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not create guest (duplicate data)")
    db.refresh(db_guest)
    return db_guest


@router.get("", response_model=List[schemas.GuestOut])
def view_guests(db: Session = Depends(get_db)):
    return db.query(models.Guest).order_by(models.Guest.id.desc()).all()


@router.get("/search", response_model=List[schemas.GuestOut])
def search_guest_by_name(name: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return (
        db.query(models.Guest)
        .filter(models.Guest.name.ilike(f"%{name}%"))
        .order_by(models.Guest.id.desc())
        .all()
    )


@router.get("/{guest_id}", response_model=schemas.GuestOut)
def get_guest(guest_id: int, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")
    return guest


@router.put("/{guest_id}", response_model=schemas.GuestOut)
def update_guest(guest_id: int, updates: schemas.GuestUpdate, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(guest, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not update guest (duplicate data)")
    db.refresh(guest)
    return guest


@router.delete("/{guest_id}", status_code=200)
def delete_guest(guest_id: int, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == guest_id).first()
    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")
    db.delete(guest)
    db.commit()
    return {"message": "Guest deleted successfully"}
