# 09. Sifat atributlari (ISO/IEC 25010) bo'yicha tekshiruv

Domla doskaga yozgan 8 ta sifat atributi bo'yicha loyiha tekshirildi (2026-yil 1-dekabr).
Har bir atribut uchun: loyihada qanday ta'minlangan, kod qayerda va tekshiruvda nima tuzatildi.

| # | Atribut | Holat |
|---|---|---|
| 1 | Functional suitability — funksional moslik | ✅ |
| 2 | Performance efficiency — unumdorlik | ✅ |
| 3 | Compatibility — moslik | ✅ |
| 4 | Usability — foydalanish qulayligi | ✅ |
| 5 | Security — xavfsizlik | ✅ |
| 6 | Maintainability — qo'llab-quvvatlash qulayligi | ✅ |
| 7 | Portability — ko'chiriluvchanlik | ✅ |
| 8 | Reliability — ishonchlilik | ✅ |

---

## 1. Functional suitability (funksional moslik)
Tizim kerakli ishlarni to'g'ri bajaradimi?

- Xona qidirish (sana, mehmonlar soni, xona turi), bron qilish, bronni ko'rish/o'zgartirish/bekor qilish, sharh, admin paneli, AI qidiruv va AI chat.
- **Bitta qoida — bitta joyda:** sana qoidalari `backend/umumiy.py` dagi `check_dates()` funksiyasida. Xona qidiruvi, AI qidiruv, yangi bron va bronni o'zgartirish — hammasi shu funksiyadan o'tadi:
  o'tgan sana, 30 kechadan ko'p, 1 yildan uzoq sana — rad etiladi.
- **Tuzatildi:** avval qidiruv `guests=-3`, o'tgan sana va 40 kechani xatosiz qabul qilardi. Endi mehmonlar soni 1–10, narx chegarasi musbat.

## 2. Performance efficiency (unumdorlik)
Tizim tez ishlaydimi, resurslarni tejaydimi?

- Server javobi ~70–80 ms (o'lchangan), javoblar gzip bilan siqiladi (`backend/main.py`).
- **Tuzatildi:** kartochkalarga 1400 px li to'liq surat yuklanardi. Endi `img/x.jpg?w=640` so'rovini Netlify Image CDN
  kichraytirib, WebP qilib beradi (`frontend/netlify.toml`, `kichikSurat()` — `frontend/js/umumiy/yordamchi.js`).
  Bosh sahifadagi suratlar **~1,8 MB → ~0,4 MB** (taxminan 4 marta yengil). Katta ko'rish oynasida asl surat qoladi.
- Suratlar brauzerda 7 kun saqlanadi (`Cache-Control`), qayta kirganda qayta yuklanmaydi.

## 3. Compatibility (moslik)
Boshqa tizimlar va qurilmalar bilan birga ishlay oladimi?

- Frontend (Netlify) va backend (Render) alohida turadi, REST API + JSON orqali gaplashadi.
- Kompyuter (1366 px) va telefon (390 px) o'lchamida barcha 9 sahifa tekshirildi: gorizontal siljish yo'q.
- CORS faqat o'z saytimizga ruxsat beradi.

## 4. Usability (foydalanish qulayligi)
Foydalanuvchi uchun qulaymi, tushunarlimi?

- Hamma matn va xato xabarlari o'zbekcha; `lang="uz"`, barcha suratlarda `alt`, barcha maydonlarda yorliq bor.
- Server uyg'onayotganda "Server uyg'onmoqda" belgisi chiqadi.
- **Tuzatildi:**
  - AI moliyaviy savolga inglizcha ("I'm sorry, but I can't help with that.") rad javob berardi — endi savol tilidagi tayyor javob (`backend/ai.py`, `is_english_refusal()`).
  - Ruscha savolga AI o'zbekcha javob berardi — endi ruscha javob qaytadi.
  - Telefonda pastki menyu havolalari 16–19 px edi (barmoq bilan bosish qiyin) — endi kamida 24 px (`frontend/style.css`).

## 5. Security (xavfsizlik)
Ma'lumotlar himoyalanganmi?

- Bronni faqat **email + bron kodi** birga to'g'ri bo'lsa ko'rish/bekor qilish mumkin (`umumiy.py`, `find_booking()`).
- Hujjat raqami javobda yashiriladi (`••••123`), admin paneli kalit bilan (`himoya.py`).
- Tezlik cheklovi: kodni tanlab topishga urinish 429 bilan to'xtatiladi.
- Saytda HSTS, CSP, X-Frame-Options va boshqa sarlavhalar (`netlify.toml`).
- **Tuzatildi:** API javoblariga ham xavfsizlik sarlavhalari qo'shildi (`backend/main.py`, `XAVFSIZLIK_SARLAVHALARI`).
- Eslatma: brauzer konsolidagi bitta CSP xabari Netlify o'zi qo'shadigan "HUD" belgisidan chiqadi, bizning kodimizdan emas — CSP uni to'g'ri bloklayapti.

## 6. Maintainability (qo'llab-quvvatlash qulayligi)
Kodni o'zgartirish, tuzatish osonmi?

- Kod modullarga bo'lingan: `routerlar/` (API), `suhbat/` (chatbot), `services.py` (biznes qoidalar), frontendda `js/umumiy/` (4 modul). Batafsil: `08-modullar.md`.
- **84 ta avtomatik test** (`backend/tests/`) va brauzerda 140 ta tekshiruv (`frontend/tests/sayt_testi.js`).
- GitHub'ga har yuborishda testlar avtomatik ishlaydi (`.github/workflows/test.yml`).

## 7. Portability (ko'chiriluvchanlik)
Boshqa muhitga ko'chirish osonmi?

- SQLAlchemy orqali: kompyuterda SQLite, internetda PostgreSQL (Neon) — kod o'zgarmaydi (`database.py`).
- Sozlamalar `.env` dan o'qiladi (`sozlamalar.py`, `.env.example`).
- Loyiha Railway'dan Render'ga ko'chirilgan — kod o'zgarmagan.
- PyCharm'da `main.py` ni Run qilsa, backend va sayt birga yonadi.

## 8. Reliability (ishonchlilik)
Tizim to'xtovsiz va xatosiz ishlaydimi?

- AI ishlamasa — zaxira model (Groq ikkinchi model), u ham ishlamasa — tayyor javoblar (`chatbot.py`).
- **Tuzatildi:**
  - Bepul Render serveri 15 daqiqada uxlab, birinchi so'rov **33 soniya** kutardi. Endi Netlify rejali funksiyasi
    (`frontend/funksiyalar/uygotish.mjs`) har 10 daqiqada (07:00–23:00) serverni uyg'otib turadi.
  - Neon bazasi uxlaganda eski ulanishlar uzilib, keyingi so'rov **500 xato** berardi (brauzerda "CORS xatosi").
    Endi `pool_pre_ping=True` (`database.py`) — ulanish ishlatishdan oldin tekshiriladi. Haqiqiy PostgreSQL'da sinaldi:
    eski kod — 500, yangi kod — 200.
