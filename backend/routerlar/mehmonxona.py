"""
routerlar/mehmonxona.py — Silk Road Grand Hotel: profil, xonalar, bron qilish, xona sharhlari.

  GET  /api/hotel, /api/rooms, /api/rooms/{id}, /api/rooms/{id}/reviews, /api/rooms/{id}/calendar (bandlik kalendari)
  POST /api/bookings, GET /api/bookings, PATCH /api/bookings/{id}, POST /api/bookings/{id}/cancel
  POST /api/reviews
"""
import re
from datetime import date, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import ai
import hotel_info
import schemas
import sozlamalar
from database import get_db
from himoya import BOOKING_LOCK, rate_limited
from models import Booking, Review, Room
from services import calc_total, free_by_night, guest_limit_problem, is_room_available, room_to_dict, rooms_to_dicts
from umumiy import all_rooms, booking_qr, booking_to_out, check_dates, find_booking

router = APIRouter()


# ----------------------------------------------------------------------------
# Mehmonxona haqida (profil, qulayliklar, hujjatlar, joylashuv)
# ----------------------------------------------------------------------------
def _floors_with_room_types(db: Session) -> list:
    """Har bir qavatga u yerdagi xona turlarini qo'shadi (bazadagi `floors` maydoni: "3–6" yoki "9")."""
    rooms = all_rooms(db).all()
    result = []
    for f in hotel_info.FLOORS:
        types = []
        for r in rooms:
            parts = [int(x) for x in str(r.floors).replace("–", "-").split("-") if x.strip().isdigit()]
            if parts and parts[0] <= f["floor"] <= parts[-1]:
                types.append({"id": r.id, "code": r.code, "name": r.name, "price": r.price_per_night})
        result.append({**f, "room_types": types})
    return result


@router.get("/api/hotel")
def hotel_profile(db: Session = Depends(get_db)):
    """Sayt "Mehmonxona haqida", "Qulayliklar", "Hujjatlar" bo'limlarini shu ma'lumotdan chizadi."""
    rooms_total = all_rooms(db).with_entities(func.coalesce(func.sum(Room.quantity), 0)).scalar()
    return {
        **hotel_info.HOTEL,
        "rooms_total": int(rooms_total),
        "room_types": all_rooms(db).count(),
        "layout": hotel_info.LAYOUT,
        "floors": _floors_with_room_types(db),
        "entrance": hotel_info.ENTRANCE,
        "staff": hotel_info.STAFF,
        "distances": hotel_info.DISTANCES,
        "facilities": hotel_info.FACILITIES,
        "fitness": hotel_info.FITNESS,
        "documents": hotel_info.DOCUMENTS,
        "policies": hotel_info.POLICIES,
        "cancellation": hotel_info.CANCELLATION,
        "audiences": hotel_info.AUDIENCES,
        "photo_credits": hotel_info.PHOTO_CREDITS,
        "gallery": hotel_info.GALLERY,
        "welcome": hotel_info.WELCOME,
        "balcony_view": hotel_info.BALCONY_VIEW,
        "booking_limits": {"same_dates": sozlamalar.MAX_ROOMS_SAME_DATES, "active": sozlamalar.MAX_ACTIVE_BOOKINGS},
    }


# ----------------------------------------------------------------------------
# Xonalar
# ----------------------------------------------------------------------------
@router.get("/api/rooms", response_model=List[schemas.RoomOut])
def list_rooms(
    room_type: Optional[str] = None,
    suited_for: Optional[str] = None,
    max_price: Optional[int] = Query(None, ge=1),
    guests: Optional[int] = Query(None, ge=1, le=10),          # bron qilishdagi kabi: 1–10 kishi
    check_in: Optional[date] = None,
    check_out: Optional[date] = None,
    only_available: bool = False,
    db: Session = Depends(get_db),
):
    if check_in and check_out:
        check_dates(check_in, check_out)                         # o'tgan sana, 30 kechadan ko'p, 1 yildan uzoq — rad etiladi
    query = all_rooms(db)
    if room_type:
        query = query.filter(Room.room_type == room_type)
    if suited_for:
        query = query.filter(Room.suited_for.contains(suited_for))     # masalan "couple", "family"
    if max_price:
        query = query.filter(Room.price_per_night <= max_price)
    if guests:
        query = query.filter(Room.capacity >= guests)

    rooms = rooms_to_dicts(db, query.order_by(Room.price_per_night).all(), check_in, check_out)
    if only_available and check_in and check_out:
        rooms = [r for r in rooms if r["available"]]
    return rooms


@router.get("/api/rooms/{room_id}", response_model=schemas.RoomOut)
def get_room(room_id: int, db: Session = Depends(get_db)):
    room = db.get(Room, room_id)
    if not room:
        raise HTTPException(404, "Xona topilmadi")
    return room_to_dict(db, room)


@router.get("/api/rooms/{room_id}/calendar")
def room_calendar(room_id: int, start: Optional[date] = None,
                  days: int = Query(62, ge=1, le=sozlamalar.CALENDAR_MAX_DAYS), db: Session = Depends(get_db)):
    """Bandlik kalendari: har bir kecha uchun shu turdagi nechta xona bo'sh (sayt buni rangli kalendar qilib ko'rsatadi)."""
    room = db.get(Room, room_id)
    if not room:
        raise HTTPException(404, "Xona topilmadi")
    start = max(start or sozlamalar.bugun(), sozlamalar.bugun())          # o'tgan kunlar uchun bron yo'q
    if start > sozlamalar.bugun() + timedelta(days=sozlamalar.MAX_DAYS_AHEAD):
        raise HTTPException(400, "Bronni eng ko'pi bilan 1 yil oldin qilish mumkin")
    return {"room_id": room.id, "quantity": room.quantity, "start": start, "nights": free_by_night(db, room, start, days)}


@router.get("/api/rooms/{room_id}/reviews", response_model=List[schemas.ReviewOut])
def room_reviews(room_id: int, db: Session = Depends(get_db)):
    if not db.get(Room, room_id):
        raise HTTPException(404, "Xona topilmadi")
    return db.query(Review).filter(Review.room_id == room_id).order_by(Review.created_at.desc()).all()


# ----------------------------------------------------------------------------
# Bronlar
# ----------------------------------------------------------------------------
def check_stay(room: Room, check_in: date, check_out: date, guests: int) -> None:
    """Sana va mehmonlar soni qoidalari (yangi bron ham, bronni o'zgartirish ham shu qoidalardan o'tadi)."""
    check_dates(check_in, check_out)
    if guests > room.capacity:
        raise HTTPException(400, f"Bu xonaga {room.capacity} kishigacha sig'adi")


@router.post("/api/bookings", response_model=schemas.BookingOut, dependencies=[rate_limited("booking", global_limit_name="BOOKING_GLOBAL_LIMIT")])
def create_booking(data: schemas.BookingCreate, db: Session = Depends(get_db)):
    room = db.get(Room, data.room_id)
    if not room:
        raise HTTPException(404, "Xona topilmadi")
    check_stay(room, data.check_in, data.check_out, data.guests)

    # "Tekshirish + saqlash" bitta bo'linmas qadam bo'lishi kerak, aks holda ikki kishi
    # bir vaqtda bosganda oxirgi xonani ikkalasi ham olib qo'yadi (double booking).
    # 1) BOOKING_LOCK — shu serverdagi so'rovlarni navbatga qo'yadi;
    # 2) with_for_update — PostgreSQL'da xona qatorini qulflaydi (SQLite'da ta'sir qilmaydi).
    with BOOKING_LOCK:
        db.query(Room).filter(Room.id == room.id).with_for_update().first()
        if not is_room_available(db, room.id, data.check_in, data.check_out):
            raise HTTPException(409, "Bu xona tanlangan sanalarda band. Kalendardan bo'sh kunlarni tanlang")
        limit = guest_limit_problem(db, data.guest_email, data.doc_number, data.check_in, data.check_out)
        if limit:
            raise HTTPException(409, limit)

        booking = Booking(
            room_id=room.id,
            guest_name=data.guest_name,
            guest_email=data.guest_email.lower(),
            guest_phone=data.guest_phone,
            check_in=data.check_in,
            check_out=data.check_out,
            guests=data.guests,
            total_price=calc_total(room, data.check_in, data.check_out, data.guests),
            doc_type=data.doc_type,
            doc_number=data.doc_number.strip(),
            is_couple=data.is_couple,
            marriage_cert_number=(data.marriage_cert_number or "").strip() or None,
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
    return booking_to_out(booking)


@router.get("/api/bookings", response_model=List[schemas.BookingOut], dependencies=[rate_limited("lookup", global_limit_name="LOOKUP_GLOBAL_LIMIT")])
def my_bookings(email: str = Query(...), code: str = Query(...), db: Session = Depends(get_db)):
    """Bronni ko'rish uchun email VA bron kodi kerak. Mos kelmasa — bo'sh ro'yxat (bron bor-yo'qligi sezdirilmaydi)."""
    booking = find_booking(db, email, code)
    return [booking_to_out(booking)] if booking else []


@router.patch("/api/bookings/{booking_id}", response_model=schemas.BookingOut, dependencies=[rate_limited("lookup", global_limit_name="LOOKUP_GLOBAL_LIMIT")])
def update_booking(booking_id: int, data: schemas.BookingUpdate, email: str = Query(...), code: str = Query(...),
                   db: Session = Depends(get_db)):
    """
    Bronni o'zgartirish: xona turi, sanalar, mehmonlar soni, telefon. Faqat email + bron kodi mos kelganda va faqat
    tasdiqlangan bron uchun. Yangi sanalar band bo'lsa — 409 (eski bron o'zgarmay qoladi). Narx qayta hisoblanadi.
    """
    booking = find_booking(db, email, code)
    if not booking or booking.id != booking_id:
        raise HTTPException(404, "Bron topilmadi")
    if booking.status != "confirmed":
        raise HTTPException(400, "Bekor qilingan bronni o'zgartirib bo'lmaydi")
    if booking.checked_in_at:
        raise HTTPException(400, "Mehmon allaqachon joylashgan: o'zgartirish faqat resepshn orqali")
    if data.only_contacts():
        # Ism, email, telefonni bron boshlangan bo'lsa ham to'g'rilash mumkin (masalan, emailda xato bo'lsa)
        return _update_contacts(db, booking, data)
    if booking.check_in < sozlamalar.bugun():
        raise HTTPException(400, "Bu bron boshlanib bo'lgan, o'zgartirib bo'lmaydi. Resepshnga murojaat qiling")
    room = db.get(Room, data.room_id or booking.room_id)
    if not room:
        raise HTTPException(404, "Xona topilmadi")
    new_in = data.check_in or booking.check_in
    new_out = data.check_out or booking.check_out
    new_guests = data.guests or booking.guests
    if booking.is_couple and new_guests < 2:
        raise HTTPException(400, "Er-xotin bo'lib joylashish uchun kamida 2 mehmon bo'lishi kerak")
    check_stay(room, new_in, new_out, new_guests)
    with BOOKING_LOCK:
        db.query(Room).filter(Room.id == room.id).with_for_update().first()
        if not is_room_available(db, room.id, new_in, new_out, exclude_booking_id=booking.id):
            raise HTTPException(409, "Tanlangan xona shu sanalarda band. Bron o'zgarmadi")
        new_email = (data.guest_email or booking.guest_email).lower()
        limit = guest_limit_problem(db, new_email, booking.doc_number, new_in, new_out, exclude_booking_id=booking.id)
        if limit:
            raise HTTPException(409, limit + ". Bron o'zgarmadi")
        booking.room_id = room.id
        booking.check_in, booking.check_out, booking.guests = new_in, new_out, new_guests
        booking.total_price = calc_total(room, new_in, new_out, new_guests)
        _set_contacts(booking, data)
        db.commit()
        db.refresh(booking)
    return booking_to_out(booking)


def _set_contacts(booking: Booking, data: schemas.BookingUpdate) -> None:
    if data.guest_name is not None:
        booking.guest_name = data.guest_name.strip()
    if data.guest_email is not None:
        booking.guest_email = data.guest_email.lower()
    if data.guest_phone is not None:
        booking.guest_phone = data.guest_phone


def _update_contacts(db: Session, booking: Booking, data: schemas.BookingUpdate) -> dict:
    """Faqat aloqa ma'lumotlari o'zgaradi. Email almashsa — shu email bo'yicha mehmon cheklovi ham tekshiriladi."""
    if data.guest_email is not None and data.guest_email.lower() != booking.guest_email:
        with BOOKING_LOCK:
            limit = guest_limit_problem(db, data.guest_email, booking.doc_number, booking.check_in, booking.check_out,
                                        exclude_booking_id=booking.id)
            if limit:
                raise HTTPException(409, limit + ". Email o'zgarmadi")
            _set_contacts(booking, data)
            db.commit()
    else:
        _set_contacts(booking, data)
        db.commit()
    db.refresh(booking)
    return booking_to_out(booking)


@router.post("/api/bookings/recover", response_model=List[schemas.BookingOut], dependencies=[rate_limited("lookup", global_limit_name="LOOKUP_GLOBAL_LIMIT")])
def recover_bookings(data: schemas.BookingRecover, db: Session = Depends(get_db)):
    """
    Bron kodi yo'qolgan bo'lsa: email + bronda yozilgan hujjat raqami ikkalasi mos kelgan faol bronlar.
    Mos kelmasa — bo'sh ro'yxat (bron bor-yo'qligi sezdirilmaydi). Tezlik cheklovi taxmin qilishga yo'l qo'ymaydi.
    """
    doc = re.sub(r"[\s\-]", "", data.doc_number).upper()
    rows = (db.query(Booking).options(joinedload(Booking.room))
            .filter(func.lower(Booking.guest_email) == data.email.lower(), Booking.doc_number == doc,
                    Booking.status == "confirmed", Booking.check_out >= sozlamalar.bugun(), Booking.checked_out_at.is_(None))
            .order_by(Booking.check_in).limit(10).all())
    return [booking_to_out(b) for b in rows]


@router.post("/api/bookings/{booking_id}/cancel", response_model=schemas.BookingOut, dependencies=[rate_limited("lookup", global_limit_name="LOOKUP_GLOBAL_LIMIT")])
def cancel_booking(booking_id: int, email: str = Query(...), code: str = Query(...), db: Session = Depends(get_db)):
    booking = find_booking(db, email, code)
    # Email yoki kod mos kelmasa ham "topilmadi" deymiz — begona bron mavjudligini bildirmaslik uchun
    if not booking or booking.id != booking_id:
        raise HTTPException(404, "Bron topilmadi")
    if booking.status == "cancelled":
        raise HTTPException(400, "Bron allaqachon bekor qilingan")
    if booking.checked_in_at:
        raise HTTPException(400, "Mehmon allaqachon joylashgan: bronni bekor qilib bo'lmaydi, resepshnga murojaat qiling")
    if booking.check_in < sozlamalar.bugun():
        # Kirish kuni o'tgan bron: mehmon kelmagan (no-show) yoki yashab ketgan — buni resepshn hal qiladi (Qoidalar: no-show)
        raise HTTPException(400, "Kirish sanasi o'tib ketgan bronni onlayn bekor qilib bo'lmaydi. Resepshnga murojaat qiling")
    booking.status = "cancelled"
    db.commit()
    db.refresh(booking)
    return booking_to_out(booking)


@router.get("/api/bookings/{booking_id}/qr", dependencies=[rate_limited("lookup", global_limit_name="LOOKUP_GLOBAL_LIMIT")])
def booking_qr_code(booking_id: int, email: str = Query(...), code: str = Query(...), db: Session = Depends(get_db)):
    """Bron QR-kodi (SVG). Mehmon resepshnda ko'rsatadi; faqat email + bron kodi mos kelsa beriladi."""
    booking = find_booking(db, email, code)
    if not booking or booking.id != booking_id:
        raise HTTPException(404, "Bron topilmadi")
    if booking.status != "confirmed":
        raise HTTPException(400, "Bekor qilingan bron uchun QR-kod berilmaydi")
    return booking_qr(booking_to_out(booking)["code"])


# ----------------------------------------------------------------------------
# Sharhlar (AI sentiment bilan)
# ----------------------------------------------------------------------------
@router.post("/api/reviews", response_model=schemas.ReviewOut, dependencies=[rate_limited("review", global_limit_name="REVIEW_GLOBAL_LIMIT")])
def create_review(data: schemas.ReviewCreate, db: Session = Depends(get_db)):
    if not db.get(Room, data.room_id):
        raise HTTPException(404, "Xona topilmadi")
    # Sharhni istalgan odam emas, faqat shu xona turida bron qilgan mehmon yozadi (bekor qilingan bron hisobga olinmaydi).
    booking = find_booking(db, data.email, data.code)
    if booking is None or booking.room_id != data.room_id or booking.status == "cancelled":
        raise HTTPException(403, "Sharhni faqat shu xonada bron qilgan mehmon qoldira oladi: bron emaili va kodini tekshiring")
    if db.query(Review).filter(Review.booking_id == booking.id).first():
        raise HTTPException(409, "Bu bron bo'yicha sharh allaqachon yozilgan: bitta bronga bitta sharh")
    label, score = ai.analyze_sentiment(data.comment, data.rating)  # <-- AI shu yerda ishlaydi
    review = Review(room_id=data.room_id, booking_id=booking.id, author=data.author, rating=data.rating, comment=data.comment,
                    sentiment=label, sentiment_score=score)
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
