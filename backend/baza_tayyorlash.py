"""
baza_tayyorlash.py — server yoqilganda bir marta ishlaydi (main.py dagi lifespan chaqiradi).

Nima qiladi:
  1) jadvallarni yaratadi;
  2) bo'sh bazaga 8 ta xona turini va namunaviy sharhlarni qo'shadi (seed.py);
  3) nom/tavsif/suratlar o'zgargan bo'lsa, mavjud bazaga ham ko'chiradi (narx va xonalar soniga tegmaydi).
YANGI USTUN qo'shsangiz (models.py): jadval eski bo'lsa, shu yerga "ALTER TABLE ... ADD COLUMN" qatorini qo'shing.
"""
from sqlalchemy import inspect, text

import sozlamalar
from database import Base, SessionLocal, engine
from seed import seed_if_empty, sync_room_display


def tayyorla() -> None:
    inspector = inspect(engine)
    if inspector.has_table("rooms") and "hotel_id" in [c["name"] for c in inspector.get_columns("rooms")] \
            and "code" not in [c["name"] for c in inspector.get_columns("rooms")]:
        raise RuntimeError("Baza eski versiyada. hotel.db faylini o'chirib, serverni qayta ishga tushiring "
                           "(PostgreSQL bo'lsa, jadvallarni qayta yarating).")
    Base.metadata.create_all(bind=engine)
    yangi_ustunlar_qosh()
    if not sozlamalar.IS_LOCAL and sozlamalar.ADMIN_KEY in sozlamalar.WEAK_ADMIN_KEYS:
        print("[OGOHLANTIRISH] ADMIN_KEY sozlanmagan yoki oson parol: admin paneli o'chiq. Render -> Environment ga uzun parol yozing.")
    db = SessionLocal()
    try:
        seed_if_empty(db)
        sync_room_display(db)
    finally:
        db.close()


# Keyinroq qo'shilgan ustunlar: eski jadvalda bo'lmasa, qo'shiladi (SQLite va PostgreSQL ikkalasida ham ishlaydi).
YANGI_USTUNLAR = {"bookings": {"checked_in_at": "TIMESTAMP", "checked_out_at": "TIMESTAMP"},
                  "reviews": {"booking_id": "INTEGER"}}


def yangi_ustunlar_qosh() -> None:
    inspector = inspect(engine)
    for jadval, ustunlar in YANGI_USTUNLAR.items():
        if not inspector.has_table(jadval):          # jadval hali yo'q bo'lsa, create_all uni to'liq yaratadi
            continue
        bor = {c["name"] for c in inspector.get_columns(jadval)}
        for nom, tur in ustunlar.items():
            if nom not in bor:
                with engine.begin() as conn:
                    conn.execute(text(f"ALTER TABLE {jadval} ADD COLUMN {nom} {tur}"))
                print(f"[BAZA] {jadval}.{nom} ustuni qo'shildi")
