"""
routerlar/admin.py — admin paneli (X-Admin-Key sarlavhasi kerak).

  GET /api/admin/stats, /api/admin/bookings
  Resepshn: GET /api/admin/bookings/find?code=..., GET /api/admin/today,
            POST /api/admin/bookings/{id}/check-in, POST /api/admin/bookings/{id}/check-out
  Mehmonlar bazasi: GET /api/admin/guests?q=..., PUT /api/admin/guests/note
"""
from datetime import date
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import schemas
import sozlamalar
from database import get_db
from himoya import require_admin
from models import Booking, GuestNote, Review, Room, utcnow
from umumiy import all_rooms, booking_by_code, booking_to_out

router = APIRouter()


# ----------------------------------------------------------------------------
# Admin panel (X-Admin-Key sarlavhasi kerak)
# ----------------------------------------------------------------------------
@router.get("/api/admin/stats", dependencies=[Depends(require_admin)])
def admin_stats(db: Session = Depends(get_db)):
    today = sozlamalar.bugun()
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


# ----------------------------------------------------------------------------
# Resepshn: QR-kod / bron kodi bo'yicha mehmonni qabul qilish
# ----------------------------------------------------------------------------
def _sana(d: date) -> str:
    return d.strftime("%d.%m.%Y")


def _bron(db: Session, booking_id: int) -> Booking:
    b = db.query(Booking).options(joinedload(Booking.room)).filter(Booking.id == booking_id).first()
    if not b:
        raise HTTPException(404, "Bron topilmadi")
    return b


@router.get("/api/admin/bookings/find", response_model=schemas.BookingOut, dependencies=[Depends(require_admin)])
def admin_find_booking(code: str = Query(..., max_length=30), db: Session = Depends(get_db)):
    """QR-koddan yoki qo'lda yozilgan bron kodi bo'yicha bron."""
    b = booking_by_code(db, code)
    if not b:
        raise HTTPException(404, "Bunday kodli bron topilmadi")
    return booking_to_out(b)


@router.get("/api/admin/today", dependencies=[Depends(require_admin)])
def admin_today(db: Session = Depends(get_db)):
    """Bugun keladiganlar (hali kelmagan), hozir mehmonxonadagilar va bugun ketadiganlar."""
    today = sozlamalar.bugun()
    q = db.query(Booking).options(joinedload(Booking.room)).filter(Booking.status == "confirmed")
    arrivals = q.filter(Booking.check_in <= today, Booking.check_out > today, Booking.checked_in_at.is_(None)).order_by(Booking.check_in).all()
    in_house = q.filter(Booking.checked_in_at.isnot(None), Booking.checked_out_at.is_(None)).order_by(Booking.check_out).all()
    return {
        "date": today,
        "arrivals": [booking_to_out(b) for b in arrivals],
        "in_house": [booking_to_out(b) for b in in_house],
        "departures_today": sum(1 for b in in_house if b.check_out <= today),
    }


@router.post("/api/admin/bookings/{booking_id}/check-in", response_model=schemas.BookingOut, dependencies=[Depends(require_admin)])
def admin_check_in(booking_id: int, db: Session = Depends(get_db)):
    """"Mehmon keldi": faqat tasdiqlangan bron, kirish sanasidan chiqish sanasigacha, bir marta."""
    b = _bron(db, booking_id)
    today = sozlamalar.bugun()
    if b.status != "confirmed":
        raise HTTPException(409, "Bron bekor qilingan — joylashtirib bo'lmaydi")
    if b.checked_in_at:
        raise HTTPException(409, "Mehmon allaqachon joylashgan")
    if today < b.check_in:
        raise HTTPException(409, f"Hali erta: bron {_sana(b.check_in)} dan boshlanadi")
    if today >= b.check_out:
        raise HTTPException(409, f"Bron muddati tugagan ({_sana(b.check_out)} gacha edi)")
    b.checked_in_at = utcnow()
    db.commit()
    db.refresh(b)
    return booking_to_out(b)


@router.post("/api/admin/bookings/{booking_id}/check-out", response_model=schemas.BookingOut, dependencies=[Depends(require_admin)])
def admin_check_out(booking_id: int, db: Session = Depends(get_db)):
    """"Mehmon ketdi": faqat joylashgan mehmon uchun, bir marta."""
    b = _bron(db, booking_id)
    if not b.checked_in_at:
        raise HTTPException(409, "Mehmon hali joylashmagan")
    if b.checked_out_at:
        raise HTTPException(409, "Mehmon allaqachon ketgan")
    b.checked_out_at = utcnow()
    db.commit()
    db.refresh(b)
    return booking_to_out(b)



# ----------------------------------------------------------------------------
# Mehmonlar bazasi: har bir mehmon (email bo'yicha) — aloqa ma'lumotlari, bronlar tarixi, xodim izohi
# ----------------------------------------------------------------------------
def _mehmonlar(db: Session) -> Dict[str, dict]:
    """Bronlardan mehmonlar ro'yxatini yig'adi (eng yangi bron ma'lumoti ustun turadi)."""
    rows = db.query(Booking).options(joinedload(Booking.room)).order_by(Booking.created_at.desc(), Booking.id.desc()).limit(5000).all()
    out: Dict[str, dict] = {}
    for b in rows:
        key = (b.guest_email or "").strip().lower()
        if not key:
            continue
        info = booking_to_out(b)
        g = out.get(key)
        if g is None:
            g = out[key] = {"email": key, "name": b.guest_name, "phone": b.guest_phone or "",
                            "bookings": 0, "cancelled": 0, "total_spent": 0, "in_house": False,
                            "first_booking": b.created_at, "last_booking": info, "codes": [], "note": "",
                            "note_updated_at": None}
        elif not g["phone"] and b.guest_phone:
            g["phone"] = b.guest_phone                       # eski bronda telefon bo'lsa — saqlab qolamiz
        g["codes"].append(info["code"])
        g["first_booking"] = b.created_at
        if b.status == "confirmed":
            g["bookings"] += 1
            g["total_spent"] += int(b.total_price or 0)
            if b.checked_in_at and not b.checked_out_at:
                g["in_house"] = True
        else:
            g["cancelled"] += 1
    for n in db.query(GuestNote).filter(GuestNote.email.in_(list(out))).all():
        out[n.email]["note"] = n.note or ""
        out[n.email]["note_updated_at"] = n.updated_at
    return out


@router.get("/api/admin/guests", dependencies=[Depends(require_admin)])
def admin_guests(q: str = Query("", max_length=100), db: Session = Depends(get_db)):
    """Mehmonlar bazasi. q — ism, email, telefon yoki bron kodi bo'yicha qidiruv."""
    guests = list(_mehmonlar(db).values())
    q = q.strip().lower()
    if q:
        raqam = "".join(ch for ch in q if ch.isdigit())
        guests = [g for g in guests if q in g["name"].lower() or q in g["email"] or q in g["note"].lower()
                  or any(q.upper() == c or q.upper() in c for c in g["codes"])
                  or (len(raqam) >= 4 and raqam in "".join(ch for ch in g["phone"] if ch.isdigit()))]
    return {"total": len(guests), "guests": guests[:300]}


@router.put("/api/admin/guests/note", dependencies=[Depends(require_admin)])
def admin_guest_note(data: schemas.GuestNoteIn, db: Session = Depends(get_db)):
    """Mehmon haqida xodim izohini saqlaydi (masalan: "kechki qo'ng'iroqni afzal ko'radi")."""
    email = data.email.strip().lower()
    if not db.query(Booking.id).filter(func.lower(Booking.guest_email) == email).first():
        raise HTTPException(404, "Bunday email bilan mehmon topilmadi")
    n = db.query(GuestNote).filter(GuestNote.email == email).first()
    if n is None:
        n = GuestNote(email=email)
        db.add(n)
    n.note = data.note.strip()
    n.updated_at = utcnow()
    db.commit()
    db.refresh(n)
    return {"email": email, "note": n.note, "updated_at": n.updated_at}
