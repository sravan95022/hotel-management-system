from datetime import date, datetime
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, ConfigDict, Field


# ---------- Guest ----------
class GuestBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    phone: str = Field(..., min_length=1, max_length=20)
    address: Optional[str] = None
    id_proof: Optional[str] = None


class GuestCreate(GuestBase):
    pass


class GuestUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    id_proof: Optional[str] = None


class GuestOut(GuestBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


# ---------- Room ----------
class RoomBase(BaseModel):
    room_number: str = Field(..., min_length=1, max_length=20)
    room_type: str = Field(..., min_length=1, max_length=50)
    price_per_night: float = Field(..., gt=0)
    capacity: int = Field(1, gt=0)
    description: Optional[str] = None
    status: Literal["available", "occupied", "maintenance"] = "available"


class RoomCreate(RoomBase):
    pass


class RoomUpdate(BaseModel):
    room_number: Optional[str] = None
    room_type: Optional[str] = None
    price_per_night: Optional[float] = None
    capacity: Optional[int] = None
    description: Optional[str] = None
    status: Optional[Literal["available", "occupied", "maintenance"]] = None


class RoomOut(RoomBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


# ---------- Booking ----------
class BookingBase(BaseModel):
    guest_id: int
    room_id: int
    check_in_date: date
    check_out_date: date


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    check_in_date: Optional[date] = None
    check_out_date: Optional[date] = None
    status: Optional[Literal["confirmed", "cancelled", "checked_out"]] = None
    room_id: Optional[int] = None


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    guest_id: int
    room_id: int
    check_in_date: date
    check_out_date: date
    total_amount: float
    status: str
    created_at: datetime
    guest_name: Optional[str] = None
    room_number: Optional[str] = None
    room_type: Optional[str] = None
