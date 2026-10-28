"""
routerlar/admin.py — admin paneli (X-Admin-Key sarlavhasi kerak).

  GET /api/admin/stats, /api/admin/bookings
"""
from datetime import date
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import schemas
from database import get_db
from himoya import require_admin
from models import Booking, Review, Room
from umumiy import all_rooms, booking_to_out

router = APIRouter()


# ----------------------------------------------------------------------------
# Admin panel (X-Admin-Key sarlavhasi kerak)
# ----------------------------------------------------------------------------
@router.get("/api/admin/stats", dependencies=[Depends(require_admin)])
def admin_stats(db: Session = Depends(get_db)):
    today = date.today()
    room_ids = all_rooms(db).with_entities(Room.id)
    total_rooms = int(all_rooms(db).with_entities(func.coalesce(func.sum(Room.quantity), 0)).scalar())   # jami xonalar
    confirmed = db.query(Booking).filter(Booking.status == "confirmed")
    occupied_now = confirmed.filter(Booking.check_in <= today, Booking.check_out > today, Booking.room_id.in_(room_ids)).count()
    revenue = db.query(func.coalesce(func.sum(Booking.total_price), 0)).filter(Booking.status == "confirmed").scalar()

    by_room = (
        db.query(Room.name, func.count(Booking.id))
        .join(Booking, Booking.room_id == Room.id)
        .filter(Booking.status == "confirmed")
        .group_by(Room.name)
        .all()
    )
    sentiments = dict(db.query(Review.sentiment, func.count(Review.id)).group_by(Review.sentiment).all())

    return {
        "total_rooms": total_rooms,
        "occupied_now": occupied_now,
        "occupancy_percent": round(occupied_now / total_rooms * 100) if total_rooms else 0,
        "confirmed_bookings": confirmed.count(),
        "cancelled_bookings": db.query(Booking).filter(Booking.status == "cancelled").count(),
        "revenue": int(revenue),
        "bookings_by_room": [{"room": name, "count": count} for name, count in by_room],
        "sentiments": {
            "positive": sentiments.get("positive", 0),
            "neutral": sentiments.get("neutral", 0),
            "negative": sentiments.get("negative", 0),
        },
    }


@router.get("/api/admin/bookings", response_model=List[schemas.BookingOut], dependencies=[Depends(require_admin)])
def admin_bookings(db: Session = Depends(get_db)):
    rows = db.query(Booking).options(joinedload(Booking.room)).order_by(Booking.created_at.desc()).limit(200).all()
    return [booking_to_out(b) for b in rows]
