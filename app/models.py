from sqlalchemy import (
    Column, Integer, String, DECIMAL, Date, DateTime, Enum, ForeignKey, func
)
from sqlalchemy.orm import relationship
from app.database import Base


class Guest(Base):
    __tablename__ = "guests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, index=True)
    email = Column(String(150), nullable=False, unique=True, index=True)
    phone = Column(String(20), nullable=False)
    address = Column(String(255), nullable=True)
    id_proof = Column(String(100), nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    bookings = relationship("Booking", back_populates="guest", cascade="all, delete")


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(20), nullable=False, unique=True, index=True)
    room_type = Column(String(50), nullable=False, index=True)
    price_per_night = Column(DECIMAL(10, 2), nullable=False)
    capacity = Column(Integer, nullable=False, default=1)
    description = Column(String(255), nullable=True)
    status = Column(
        Enum("available", "occupied", "maintenance", name="room_status"),
        nullable=False,
        default="available",
    )
    created_at = Column(DateTime, server_default=func.now())

    bookings = relationship("Booking", back_populates="room", cascade="all, delete")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    guest_id = Column(Integer, ForeignKey("guests.id", ondelete="CASCADE"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id", ondelete="CASCADE"), nullable=False)
    check_in_date = Column(Date, nullable=False)
    check_out_date = Column(Date, nullable=False)
    total_amount = Column(DECIMAL(10, 2), nullable=False, default=0)
    status = Column(
        Enum("confirmed", "cancelled", "checked_out", name="booking_status"),
        nullable=False,
        default="confirmed",
    )
    created_at = Column(DateTime, server_default=func.now())

    guest = relationship("Guest", back_populates="bookings")
    room = relationship("Room", back_populates="bookings")
