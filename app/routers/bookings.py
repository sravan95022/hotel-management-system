from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import List

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


def _to_booking_out(b: models.Booking) -> schemas.BookingOut:
    return schemas.BookingOut(
        id=b.id,
        guest_id=b.guest_id,
        room_id=b.room_id,
        check_in_date=b.check_in_date,
        check_out_date=b.check_out_date,
        total_amount=float(b.total_amount),
        status=b.status,
        created_at=b.created_at,
        guest_name=b.guest.name if b.guest else None,
        room_number=b.room.room_number if b.room else None,
        room_type=b.room.room_type if b.room else None,
    )


def _booking_query(db: Session):
    return db.query(models.Booking).options(
        joinedload(models.Booking.guest), joinedload(models.Booking.room)
    )


@router.post("", response_model=schemas.BookingOut, status_code=201)
def book_room(booking: schemas.BookingCreate, db: Session = Depends(get_db)):
    guest = db.query(models.Guest).filter(models.Guest.id == booking.guest_id).first()
    if not guest:
        raise HTTPException(status_code=404, detail="Guest not found")

    room = db.query(models.Room).filter(models.Room.id == booking.room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    if booking.check_out_date <= booking.check_in_date:
        raise HTTPException(status_code=400, detail="Check-out date must be after check-in date")

    if room.status != "available":
        raise HTTPException(status_code=400, detail="Room is not available for booking")

    nights = (booking.check_out_date - booking.check_in_date).days
    total_amount = float(room.price_per_night) * nights

    db_booking = models.Booking(
        guest_id=booking.guest_id,
        room_id=booking.room_id,
        check_in_date=booking.check_in_date,
        check_out_date=booking.check_out_date,
        total_amount=total_amount,
        status="confirmed",
    )
    room.status = "occupied"
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)

    full = _booking_query(db).filter(models.Booking.id == db_booking.id).first()
    return _to_booking_out(full)


@router.get("", response_model=List[schemas.BookingOut])
def view_all_bookings(db: Session = Depends(get_db)):
    bookings = _booking_query(db).order_by(models.Booking.id.desc()).all()
    return [_to_booking_out(b) for b in bookings]


@router.get("/search", response_model=List[schemas.BookingOut])
def search_booking_by_guest_name(
    guest_name: str = Query(..., min_length=1), db: Session = Depends(get_db)
):
    bookings = (
        _booking_query(db)
        .join(models.Guest)
        .filter(models.Guest.name.ilike(f"%{guest_name}%"))
        .order_by(models.Booking.id.desc())
        .all()
    )
    return [_to_booking_out(b) for b in bookings]


@router.get("/{booking_id}", response_model=schemas.BookingOut)
def get_booking(booking_id: int, db: Session = Depends(get_db)):
    booking = _booking_query(db).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return _to_booking_out(booking)


@router.put("/{booking_id}", response_model=schemas.BookingOut)
def update_booking(booking_id: int, updates: schemas.BookingUpdate, db: Session = Depends(get_db)):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    data = updates.model_dump(exclude_unset=True)

    new_room_id = data.get("room_id", booking.room_id)
    new_check_in = data.get("check_in_date", booking.check_in_date)
    new_check_out = data.get("check_out_date", booking.check_out_date)

    if new_check_out <= new_check_in:
        raise HTTPException(status_code=400, detail="Check-out date must be after check-in date")

    # Handle room change
    if new_room_id != booking.room_id:
        new_room = db.query(models.Room).filter(models.Room.id == new_room_id).first()
        if not new_room:
            raise HTTPException(status_code=404, detail="Room not found")
        if new_room.status != "available":
            raise HTTPException(status_code=400, detail="New room is not available")
        old_room = db.query(models.Room).filter(models.Room.id == booking.room_id).first()
        if old_room and booking.status == "confirmed":
            old_room.status = "available"
        new_room.status = "occupied"
        booking.room_id = new_room_id
        room_for_price = new_room
    else:
        room_for_price = db.query(models.Room).filter(models.Room.id == booking.room_id).first()

    # Handle status change (e.g. cancel / check-out)
    new_status = data.get("status", booking.status)
    if new_status != booking.status:
        room = db.query(models.Room).filter(models.Room.id == booking.room_id).first()
        if new_status == "cancelled" and booking.status == "confirmed":
            if room:
                room.status = "available"
        elif new_status == "confirmed" and booking.status in ("cancelled", "checked_out"):
            if room and room.status != "available":
                raise HTTPException(status_code=400, detail="Room is no longer available")
            if room:
                room.status = "occupied"
        elif new_status == "checked_out":
            if room:
                room.status = "available"
        booking.status = new_status

    booking.check_in_date = new_check_in
    booking.check_out_date = new_check_out

    nights = (new_check_out - new_check_in).days
    if room_for_price:
        booking.total_amount = float(room_for_price.price_per_night) * nights

    db.commit()
    full = _booking_query(db).filter(models.Booking.id == booking.id).first()
    return _to_booking_out(full)


@router.delete("/{booking_id}", status_code=200)
def cancel_booking(booking_id: int, db: Session = Depends(get_db)):
    """Cancels the booking and frees up the room. The booking record is kept
    with status='cancelled' for history rather than being hard-deleted."""
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status == "confirmed":
        room = db.query(models.Room).filter(models.Room.id == booking.room_id).first()
        if room:
            room.status = "available"

    booking.status = "cancelled"
    db.commit()
    return {"message": "Booking cancelled successfully"}
