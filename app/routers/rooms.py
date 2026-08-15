from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/rooms", tags=["Rooms"])


@router.post("", response_model=schemas.RoomOut, status_code=201)
def add_room(room: schemas.RoomCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Room).filter(models.Room.room_number == room.room_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="A room with this number already exists")
    db_room = models.Room(**room.model_dump())
    db.add(db_room)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not create room (duplicate data)")
    db.refresh(db_room)
    return db_room


@router.get("", response_model=List[schemas.RoomOut])
def view_rooms(db: Session = Depends(get_db)):
    return db.query(models.Room).order_by(models.Room.id.desc()).all()


@router.get("/available", response_model=List[schemas.RoomOut])
def view_available_rooms(db: Session = Depends(get_db)):
    return (
        db.query(models.Room)
        .filter(models.Room.status == "available")
        .order_by(models.Room.id.desc())
        .all()
    )


@router.get("/search", response_model=List[schemas.RoomOut])
def search_room_by_type(room_type: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return (
        db.query(models.Room)
        .filter(models.Room.room_type.ilike(f"%{room_type}%"))
        .order_by(models.Room.id.desc())
        .all()
    )


@router.get("/{room_id}", response_model=schemas.RoomOut)
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room


@router.put("/{room_id}", response_model=schemas.RoomOut)
def update_room(room_id: int, updates: schemas.RoomUpdate, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(room, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Could not update room (duplicate data)")
    db.refresh(room)
    return room


@router.delete("/{room_id}", status_code=200)
def delete_room(room_id: int, db: Session = Depends(get_db)):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    db.delete(room)
    db.commit()
    return {"message": "Room deleted successfully"}
