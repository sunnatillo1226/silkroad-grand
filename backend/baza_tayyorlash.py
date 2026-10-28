"""
baza_tayyorlash.py — server yoqilganda bir marta ishlaydi (main.py dagi lifespan chaqiradi).

Nima qiladi:
  1) jadvallarni yaratadi;
  2) bo'sh bazaga 8 ta xona turini va namunaviy sharhlarni qo'shadi (seed.py);
  3) nom/tavsif/suratlar o'zgargan bo'lsa, mavjud bazaga ham ko'chiradi (narx va xonalar soniga tegmaydi).
YANGI USTUN qo'shsangiz (models.py): jadval eski bo'lsa, shu yerga "ALTER TABLE ... ADD COLUMN" qatorini qo'shing.
"""
from sqlalchemy import inspect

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
    if not sozlamalar.IS_LOCAL and sozlamalar.ADMIN_KEY in sozlamalar.WEAK_ADMIN_KEYS:
        print("[OGOHLANTIRISH] ADMIN_KEY sozlanmagan yoki oson parol: admin paneli o'chiq. Render -> Environment ga uzun parol yozing.")
    db = SessionLocal()
    try:
        seed_if_empty(db)
        sync_room_display(db)
    finally:
        db.close()
