"""
services.py — biznes mantiq (qoidalar).

routerlar/ papkasi faqat so'rovni qabul qiladi, haqiqiy ishni shu fayldagi funksiyalar bajaradi:
  - xona bandmi yoki yo'qmi tekshirish, har kecha nechta xona bo'shligi (kalendar uchun)
  - bitta mehmon nechta xona bron qila olishi (cheklov)
  - jami narxni hisoblash
  - AI filtrlariga ko'ra xonalarni baholab saralash
"""
from datetime import date, timedelta
from typing import List, Optional

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

import hotel_info
import sozlamalar
from models import Booking, Review, Room


def _per_night(rows, check_in: date, check_out: date) -> List[int]:
    """Bronlar ro'yxatidan [check_in, check_out) oralig'idagi har bir kecha uchun band soni ro'yxatini tuzadi."""
    counts = [0] * (check_out - check_in).days
    for b_in, b_out in rows:
        for k in range((max(b_in, check_in) - check_in).days, (min(b_out, check_out) - check_in).days):
            counts[k] += 1
    return counts


def peak_occupancy(db: Session, check_in: date, check_out: date, room_id: Optional[int] = None,
                   exclude_booking_id: Optional[int] = None) -> dict:
    """
    Har bir xona turi uchun: [check_in, check_out) oraliqdagi ENG BAND KECHADA nechta xona band? -> {room_id: son}

    Kesishish qoidasi: eski.check_in < yangi.check_out VA eski.check_out > yangi.check_in.
    Mehmonxonada bir turdagi xona ko'p bo'ladi (quantity), shuning uchun "band/bo'sh" emas, har kechani
    alohida sanaymiz: xona turi faqat biror kechada hamma xonalari band bo'lsa to'ladi.
    Hammasi BITTA so'rov bilan olinadi.
    """
    if check_out <= check_in:        # noto'g'ri sanalar: hisoblash uchun kecha yo'q
        return {}
    query = db.query(Booking.room_id, Booking.check_in, Booking.check_out).filter(
        Booking.status == "confirmed", Booking.check_in < check_out, Booking.check_out > check_in
    )
    if room_id is not None:
        query = query.filter(Booking.room_id == room_id)
    if exclude_booking_id is not None:                # bronni o'zgartirganda uning eski sanalari "band" hisoblanmasin
        query = query.filter(Booking.id != exclude_booking_id)
    by_room = {}                                     # {room_id: [(kirish, chiqish), ...]}
    for rid, b_in, b_out in query.all():
        by_room.setdefault(rid, []).append((b_in, b_out))
    return {rid: max(_per_night(rows, check_in, check_out)) for rid, rows in by_room.items()}


def free_by_night(db: Session, room: Room, start: date, days: int) -> List[dict]:
    """Bandlik kalendari: start dan boshlab `days` kecha uchun har kecha nechta xona BO'SH -> [{date, free}]."""
    end = start + timedelta(days=days)
    rows = db.query(Booking.check_in, Booking.check_out).filter(
        Booking.room_id == room.id, Booking.status == "confirmed", Booking.check_in < end, Booking.check_out > start
    ).all()
    busy = _per_night(rows, start, end)
    return [{"date": start + timedelta(days=i), "free": max(0, room.quantity - n)} for i, n in enumerate(busy)]


def guest_limit_problem(db: Session, email: str, doc_number: str, check_in: date, check_out: date,
                        exclude_booking_id: Optional[int] = None) -> Optional[str]:
    """
    Bitta mehmon cheklovi. "Bitta mehmon" = bir xil email YOKI bir xil hujjat raqami (emailni almashtirib
    cheklovni chetlab o'tib bo'lmaydi). Muammo bo'lsa — tushunarli matn, bo'lmasa None.
      1) Bir kechaga eng ko'pi bilan MAX_ROOMS_SAME_DATES ta xona (masalan 3).
      2) Jami eng ko'pi bilan MAX_ACTIVE_BOOKINGS ta faol bron (hali tugamagan, bekor qilinmagan).
    Bronni o'zgartirishda (exclude_booking_id) shu bronning o'zi hisobga olinmaydi va 2-qoida tekshirilmaydi.
    """
    same_person = [Booking.guest_email == (email or "").lower()]
    if doc_number:
        same_person.append(Booking.doc_number == doc_number)
    mine = db.query(Booking).filter(Booking.status == "confirmed", or_(*same_person))
    if exclude_booking_id is not None:
        mine = mine.filter(Booking.id != exclude_booking_id)
    reception = hotel_info.HOTEL["phone"]
    rows = mine.filter(Booking.check_in < check_out, Booking.check_out > check_in).with_entities(Booking.check_in, Booking.check_out).all()
    if rows and max(_per_night(rows, check_in, check_out)) >= sozlamalar.MAX_ROOMS_SAME_DATES:
        return (f"Bitta mehmon bir xil sanalarga ko'pi bilan {sozlamalar.MAX_ROOMS_SAME_DATES} ta xona bron qila oladi. "
                f"Ko'proq xona (guruh broni) uchun resepshnga murojaat qiling: {reception}")
    if exclude_booking_id is None and mine.filter(Booking.check_out > sozlamalar.bugun()).count() >= sozlamalar.MAX_ACTIVE_BOOKINGS:
        return (f"Sizda allaqachon {sozlamalar.MAX_ACTIVE_BOOKINGS} ta faol bron bor — bu eng ko'pi. "
                f"Keraksizini «Bronlarim» sahifasida bekor qiling yoki resepshnga murojaat qiling: {reception}")
    return None


def is_room_available(db: Session, room_id: int, check_in: date, check_out: date, exclude_booking_id: Optional[int] = None) -> bool:
    """Shu turdan kamida bitta xona shu sanalarda bo'shmi?"""
    room = db.get(Room, room_id)
    if room is None:
        return False
    busiest = peak_occupancy(db, check_in, check_out, room_id, exclude_booking_id).get(room_id, 0)
    return room.quantity - busiest > 0


# Qo'shimcha karavot (hotel_info.py dagi qoida: "Qo'shimcha karavot: 15$ / kecha").
# Deluxe'da king-size karavot 2 kishilik — 3-mehmon qo'shimcha karavotda yotadi.
# Boshqa xonalarda har mehmonga o'z joyi bor (Junior Suite'da divan-karavot narxga kiritilgan).
EXTRA_BED_PRICE = 15
INCLUDED_GUESTS = {"DLX": 2}


def included_guests(room: Room) -> int:
    """Narxga kiritilgan mehmonlar soni; undan ortig'i qo'shimcha karavotda."""
    return INCLUDED_GUESTS.get(room.code, room.capacity)


def calc_total(room: Room, check_in: date, check_out: date, guests: int = 1) -> int:
    """Jami narx = kechalar × (xona narxi + qo'shimcha karavotlar × 15$)."""
    nights = (check_out - check_in).days
    extra_beds = max(0, guests - included_guests(room))
    return nights * (room.price_per_night + extra_beds * EXTRA_BED_PRICE)


def rating_stats(db: Session) -> dict:
    """
    BARCHA xonalarning o'rtacha reytingi va sharhlar sonini BITTA so'rov bilan oladi.
    Natija: {room_id: (o'rtacha, soni)}.
    (Avval har bir xona uchun alohida so'rov ketardi — bu "N+1 muammosi" va sekin ishlardi.)
    """
    rows = db.query(Review.room_id, func.avg(Review.rating), func.count(Review.id)).group_by(Review.room_id).all()
    return {room_id: (round(float(avg), 1), count) for room_id, avg, count in rows}


def rooms_to_dicts(db: Session, rooms: List[Room], check_in: Optional[date] = None,
                   check_out: Optional[date] = None) -> List[dict]:
    """Ko'p xonani tez aylantirish: jami 2 ta so'rov (reyting + bandlik), xonalar sonidan qat'i nazar."""
    stats = rating_stats(db)
    busy = peak_occupancy(db, check_in, check_out) if check_in and check_out else None
    result = []
    for room in rooms:
        avg, count = stats.get(room.id, (None, 0))
        remaining = None if busy is None else max(0, room.quantity - busy.get(room.id, 0))
        result.append(_room_dict(room, avg, count, None if remaining is None else remaining > 0, remaining))
    return result


def room_to_dict(db: Session, room: Room, available: Optional[bool] = None) -> dict:
    """BITTA xonani aylantiradi (xona sahifasi uchun)."""
    avg, count = (
        db.query(func.avg(Review.rating), func.count(Review.id)).filter(Review.room_id == room.id).one()
    )
    return _room_dict(room, round(float(avg), 1) if avg else None, count, available)


def _split(text: str) -> List[str]:
    return [t.strip() for t in (text or "").split(",") if t.strip()]


def _room_dict(room: Room, avg: Optional[float], count: int, available: Optional[bool],
               remaining: Optional[int] = None) -> dict:
    """Room obyektini API javobiga mos lug'atga aylantiradi."""
    return {
        "id": room.id,
        "code": room.code,
        "name": room.name,
        "room_type": room.room_type,
        "price_per_night": room.price_per_night,
        "capacity": room.capacity,
        "included_guests": included_guests(room),
        "extra_bed_price": EXTRA_BED_PRICE if included_guests(room) < room.capacity else 0,
        "quantity": room.quantity,
        "size_m2": room.size_m2,
        "bed_type": room.bed_type,
        "view": room.view,
        "floor": room.floor,
        "floors": room.floors,
        "suited_for": _split(room.suited_for),
        "amenities": _split(room.amenities),
        "description": room.description,
        "image_url": room.image_url,
        "images": _images(room.images, room.image_url),
        "avg_rating": avg,
        "review_count": count,
        "available": available,
        "remaining": remaining,
    }


def _images(raw: str, fallback: str = "") -> List[dict]:
    """'yo'l|izoh;yo'l|izoh' qatorini [{src, caption}] ro'yxatiga aylantiradi."""
    out = []
    for part in (raw or "").split(";"):
        if part.strip():
            src, _, cap = part.partition("|")
            out.append({"src": src.strip(), "caption": cap.strip()})
    if not out and fallback:
        out.append({"src": fallback, "caption": ""})
    return out


def rank_rooms(rooms: List[dict], filters: dict) -> List[dict]:
    """
    AI ajratgan filtrlarga qarab har bir xonaga ball beradi va eng mosini birinchi qo'yadi.
    Ball tizimi: tur mos +3, "kimlar uchun" mos +3, har bir qulaylik +2, sig'im yetarli +2 (yetmasa xona
    chiqarib tashlanadi), narx limiti ichida +2 (oshsa xona chiqarib tashlanadi), bo'sh bo'lsa +1.
    """
    result = []
    for room in rooms:
        score = 0
        reasons = []

        guests = filters.get("guests")
        if guests:
            if room["capacity"] < guests:
                continue  # sig'maydi — ko'rsatmaymiz
            score += 2
            reasons.append(f"{guests} kishi sig'adi")

        max_price = filters.get("max_price")
        if max_price:
            if room["price_per_night"] > max_price:
                continue
            score += 2
            reasons.append(f"{max_price}$ ichida")

        if filters.get("room_type") and room["room_type"] == filters["room_type"]:
            score += 3
            reasons.append("so'ralgan tur")

        audience = filters.get("audience")
        if audience and audience in room.get("suited_for", []):
            score += 3
            reasons.append("sizga mos")

        for amenity in filters.get("amenities", []):
            if amenity in room["amenities"]:
                score += 2
                reasons.append(amenity)

        if room.get("available") is True:
            score += 1

        result.append({**room, "match_score": score, "match_reasons": reasons})

    # So'ralgan qulayliklar (jakuzi, balkon...) eng muhim: ularning hammasi bor xonalar birinchi turadi
    wanted = filters.get("amenities", [])
    result.sort(key=lambda r: (-sum(a in r["amenities"] for a in wanted), -r["match_score"], r["price_per_night"]))
    return result
