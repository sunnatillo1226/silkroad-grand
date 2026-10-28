"""
umumiy.py — bir nechta bo'limda kerak bo'ladigan kichik yordamchi funksiyalar
(xonalar ro'yxati, bron kodi, bronni email + kod bo'yicha topish, bronni javobga aylantirish).
"""
import re
from typing import Optional

from sqlalchemy.orm import Session

from models import Booking, Room


def all_rooms(db: Session):
    """Mehmonxonaning barcha xona turlari: profil, AI, qavatlar shu xonalarga tayanadi."""
    return db.query(Room)


def booking_code(b: Booking) -> str:
    """Bron kodi: SR-2026-00001 (yil + tartib raqami). Mehmon bronni ko'rish/bekor qilish uchun shu koddan foydalanadi."""
    return f"SR-{b.created_at.year}-{b.id:05d}"


def find_booking(db: Session, email: str, code: str) -> Optional[Booking]:
    """
    Bronni faqat email VA bron kodi BIRGA mos kelganda topadi.
    (Faqat email yetarli bo'lsa, birovning emailini bilgan odam uning ismi, telefoni va bronlarini ko'rib,
    bekor qila olardi.)
    """
    m = re.fullmatch(r"SR-(\d{4})-(\d{1,9})", (code or "").strip().upper())
    if not m:
        return None
    booking = db.get(Booking, int(m.group(2)))
    if booking is None or booking.guest_email != (email or "").strip().lower():
        return None
    return booking if booking_code(booking) == f"SR-{m.group(1)}-{int(m.group(2)):05d}" else None


def booking_to_out(b: Booking) -> dict:
    return {
        "id": b.id, "code": booking_code(b), "room_id": b.room_id, "room_name": b.room.name,
        "guest_name": b.guest_name, "guest_email": b.guest_email, "guest_phone": b.guest_phone,
        "check_in": b.check_in, "check_out": b.check_out, "guests": b.guests,
        "total_price": b.total_price, "status": b.status, "created_at": b.created_at,
        "doc_type": b.doc_type or None,
        "doc_number_masked": ("•" * 4 + b.doc_number[-3:]) if b.doc_number else None,   # to'liq raqam qaytarilmaydi
        "is_couple": bool(b.is_couple),
    }
