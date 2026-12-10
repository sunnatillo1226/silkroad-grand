# Backend: qayerda nima turadi

Birinchi marta ochgan odam uchun qisqa xarita. Kod FastAPI'da, nomlar iloji boricha o'zbekcha.

```
backend/
├── main.py                 ← KIRISH NUQTASI (kichik): ilovani yig'adi, routerlarni ulaydi
├── routerlar/              ← API manzillar (endpointlar)
│   ├── mehmonxona.py         profil, xonalar, bron qilish/ko'rish/o'zgartirish/bekor qilish, sharhlar
│   ├── yordamchi_ai.py       AI chat va AI qidiruv
│   └── admin.py              admin paneli (X-Admin-Key kerak)
├── services.py             ← qoidalar: xona band-bo'shligi (peak_occupancy), narx, xonalarni ball bilan saralash
├── models.py               ← baza jadvallari: Room, Booking, Review, GuestNote
├── schemas.py              ← so'rov/javob shakllari va tekshiruvlar (hujjat raqami, telefon, er-xotin qoidasi)
├── hotel_info.py           ← mehmonxona haqida barcha ma'lumot (bino, qavatlar, hujjatlar, qoidalar, galereya)
├── seed.py                 ← 8 xona turi (84 xona) va namunaviy sharhlar
├── ai.py                   ← sun'iy intellekt: Groq (gpt-oss-120b -> gpt-oss-20b) yoki Hugging Face; ishlamasa zaxira rejim
├── chatbot.py              ← suhbat modulining INTERFEYSI: tashqariga faqat reply(), suggestions_for(), photo_images() ...
├── suhbat/                 ← suhbat mexanizmi (AI'siz ham javob beradi), 8 modul:
│   ├── matn.py               matnni normallashtirish, so'z qidirish, tilni aniqlash
│   ├── tillar.py             ko'p tillilik, til almashtirish buyrug'i
│   ├── xonalar.py            savoldan xona nomini topish
│   ├── mavzular.py           MA'LUMOT: mavzular, tayyor javoblar, takliflar
│   ├── tahlil.py             mavzuga ball berish, xona tavsiya qilish
│   ├── rasmlar.py            rasm so'ralgan savollar
│   ├── joylashuv.py          manzil so'ralsa: xarita va yo'l ko'rsatish havolalari
│   └── javob.py              yakuniy javobni tanlash (asosiy mantiq)
├── sozlamalar.py           ← sozlamalar va chegaralar bir joyda (.env dan o'qiladi)
├── himoya.py               ← admin kaliti, tezlik cheklovi, qo'sh bronga qarshi qulf
├── umumiy.py               ← bron kodi (SR-2026-00001), bronni email + kod bilan topish
├── baza_tayyorlash.py      ← server yonganda: jadvallar va boshlang'ich ma'lumot
├── database.py             ← bazaga ulanish (lokal: SQLite, bulut: PostgreSQL (Neon))
└── tests/                  ← avtomatik testlar (pytest)
```

## Bir so'rov qanday yuradi (misol: bron qilish)

```
Brauzer: POST /api/bookings
   → main.py                          (routerni topadi)
   → routerlar/mehmonxona.py          (create_booking)
   → schemas.py                       (ma'lumotni tekshiradi: hujjat, telefon, sana)
   → services.py                      (is_room_available: shu kechalarda xona bormi?)
   → models.py + database.py          (bazaga yozadi)
   ← JSON javob (bron kodi bilan) → frontend/js/xona.js "Bron tasdiqlandi" ni chizadi
```

## Qayerni o'zgartiraman?

| Men xohlayman... | Qaysi fayl |
|---|---|
| xona narxi, nomi, tavsifi, suratlari | `seed.py`: nom, tavsif va suratlar server yonganda bazaga ko'chiriladi (`sync_room_display`); narx va xonalar soni faqat bo'sh bazaga yoziladi — ishlayotgan bazada SQL bilan o'zgartiriladi (admin panelda xonani tahrirlash yo'q) |
| mehmonxona haqidagi matn, hujjatlar, qoidalar | `hotel_info.py` |
| yangi API manzil | `routerlar/*.py` (yangi fayl bo'lsa, `main.py` dagi ro'yxatga qo'shing) |
| bazaga yangi ustun | `models.py` + `baza_tayyorlash.py` ga `ALTER TABLE` qatori |
| bron qoidalari (30 kecha, 1 yil) | `sozlamalar.py` |
| so'rovlar chegarasi, admin paroli | `sozlamalar.py` / `.env` |
| AI xizmati, modeli, kaliti | `ai.py` (+ Render'da `GROQ_API_KEY`) |
| AI'siz javoblar (tayyor matnlar) | `suhbat/mavzular.py` |
| tilni aniqlash | `suhbat/matn.py`, `suhbat/tillar.py` |

## Ishga tushirish va test

```
cd backend
pip install -r requirements.txt
uvicorn main:app --reload          # http://127.0.0.1:8000/docs
pip install -r requirements-dev.txt
python -m pytest -q                # 124 test
```
