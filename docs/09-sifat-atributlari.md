# 09. Sifat atributlari (ISO/IEC 25010) bo'yicha tekshiruv

Domla doskaga yozgan 8 ta sifat atributi bo'yicha loyiha tekshirildi: 1-tekshiruv 2026-yil 1-dekabr,
2-tekshiruv 2026-yil 9-dekabr (jonli sayt, server va kod noldan qayta sinaldi).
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
- Email va telefon server va formada bir xil tekshiriladi (`backend/schemas.py`, `clean_phone()`): `abc`, `ali@`, `ali@mail` kabi email
  va harfli, juda qisqa yoki juda uzun telefon rad etiladi (9-dekabr jonli saytda sinaldi).
- **9-dekabr, yangi imkoniyatlar** (hammasi testlangan):
  - **QR-kod va resepshn:** bron tasdiqlangach mehmonga QR-kod beriladi (bron oynasi va «Mening bronlarim»). Resepshn uni telefon
    kamerasi bilan skanerlaydi — admin panel shu bron bilan ochiladi, "Mehmon keldi" / "Mehmon ketdi" bosiladi
    (`routerlar/admin.py`: `/api/admin/bookings/find`, `/check-in`, `/check-out`, `/api/admin/today`). Joylashgan mehmon bronni
    saytdan bekor qila olmaydi. Bazaga `checked_in_at`, `checked_out_at` ustunlari server yonganda o'zi qo'shiladi
    (`baza_tayyorlash.py`, PostgreSQL'da sinalgan).
  - **Fitnes:** ayollar va erkaklar uchun alohida zallar (`hotel_info.FITNESS`) — Qulayliklar sahifasi, qavatlar va AI chat.
  - **AI chatda joylashuv:** manzil so'ralsa javob ostida xarita va "Google Maps", "Yandex Xaritalar", "Yo'l ko'rsatish"
    tugmalari (`suhbat/joylashuv.py`).
  - Bosh sahifada "Dam olish kunlari bo'sh xonalar" va "Oilalar uchun", xona oynasida "O'xshash xonalar",
    Qoidalarda "Bekor qilish va pul qaytarish" jadvali (`hotel_info.CANCELLATION`).
- **Bo'sh xonalar soni serverdagi bazada hisoblanadi**, shuning uchun bron qilingan zahoti boshqa qurilmada ham yangilanadi.
  Jonli sinov (Prezident lyuksi, 2 ta): 2 → 1 → 0 ("Bu sanalarda band", yangi bron 409 bilan rad) → bekor qilingach yana 2.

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

- Hamma matn va xato xabarlari o'zbekcha; `lang="uz"`, barcha maydonlarda yorliq bor.
- Server uyg'onayotganda "Server uyg'onmoqda" belgisi chiqadi.
- **Tuzatildi:**
  - AI moliyaviy savolga inglizcha ("I'm sorry, but I can't help with that.") rad javob berardi — endi savol tilidagi tayyor javob (`backend/ai.py`, `is_english_refusal()`).
  - Ruscha savolga AI o'zbekcha javob berardi — endi ruscha javob qaytadi.
  - Telefonda pastki menyu havolalari 16–19 px edi (barmoq bilan bosish qiyin) — endi kamida 24 px (`frontend/style.css`).
  - **9-dekabr:** xona kartochkasi suratlarida `alt` bo'sh edi — endi xona nomi yoziladi (`frontend/js/xona.js`);
    havola rangi kontrasti yetarli emas edi — `--firuza` rangi to'qroq qilindi (`frontend/style.css`).
  - **9-dekabr:** ruscha savolga AI ukraincha javob berdi, inglizcha savolga o'zbekcha javob berdi — endi bunday javob
    savol tilidagi tayyor javobga almashtiriladi (`backend/ai.py`, `UZBEK_KIRILL`, `clearly_not_english()`).
  - **9-dekabr:** "Kreditim bor, qanday qaytaraman?" savoliga chat bron bekor qilish qoidasini aytardi — endi mavzudan tashqari
    deb javob beradi (`backend/suhbat/mavzular.py`); "Uy hayvoni bilan kelsam bo'ladimi?" kechasi kelish deb tushunilardi —
    endi hayvonlar qoidasi aytiladi (`backend/suhbat/javob.py`).
  - **9-dekabr:** ichki sahifalarda sarlavha (h1) `<main>` dan tashqarida edi — endi ichida; axe tekshiruvi 11 sahifaning
    hammasida xatosiz. Telefon maydoni qavsli yozuvni (`+998 (90) 123-45-67`) qabul qiladi, `0000000000` ni rad etadi.
  - **9-dekabr:** Google "Kutib olish" sahifasi tavsifiga "Serverga ulanib bo'lmadi" xatosini yozib olgan edi
    (robot kirganda server uxlagan). Endi xato xabarlarida `data-nosnippet` bor — Google ularni tavsifga olmaydi.
  - **9-dekabr:** bosh sahifadagi "Eng yuqori baholagan xonalar" (oldin "Eng ko'p tanlagan" deb nomlangan) va "Mehmonxona haqida" bloklari HTML'da bo'sh edi (server javobini
    kutardi) — endi 4 ta xona kartochkasi va 7 ta fakt (Amir Temur xiyobonigacha 270 m bilan) boshidanoq turadi; test ular bazadagi
    ma'lumot bilan bir xilligini tekshiradi. AI qidiruv maydoni uzun matnda pastga kengayadi (telefonda matn kesilmaydi).

## 5. Security (xavfsizlik)
Ma'lumotlar himoyalanganmi?

- Bronni faqat **email + bron kodi** birga to'g'ri bo'lsa ko'rish/bekor qilish mumkin (`umumiy.py`, `find_booking()`).
- Hujjat raqami javobda yashiriladi (`••••123`), admin paneli kalit bilan (`himoya.py`).
- Tezlik cheklovi: kodni tanlab topishga urinish 429 bilan to'xtatiladi.
- Saytda HSTS, CSP, X-Frame-Options va boshqa sarlavhalar (`netlify.toml`).
- **Tuzatildi:** API javoblariga ham xavfsizlik sarlavhalari qo'shildi (`backend/main.py`, `XAVFSIZLIK_SARLAVHALARI`).
- **9-dekabr tuzatildi:**
  - Admin kalitini 40 marta xato yuborsa ham bloklanmasdi. Endi daqiqada 10 ta xato urinishdan keyin admin 1 daqiqa
    qulflanadi — 429 (`backend/himoya.py`, `ADMIN_FAIL_LIMIT`). Jonli saytda sinaldi: 10 ta 401, keyin 429.
  - IP bo'yicha chegarani `X-Forwarded-For` sarlavhasini soxtalashtirib aylanib o'tish mumkin edi. Endi "Mening bronlarim"
    so'rovlarining barcha IP uchun umumiy chegarasi ham bor — daqiqasiga 150 (`LOOKUP_GLOBAL_LIMIT`, `sozlamalar.py`).
- Eslatma: brauzer konsolidagi bitta CSP xabari Netlify o'zi qo'shadigan "HUD" belgisidan chiqadi, bizning kodimizdan emas — CSP uni to'g'ri bloklayapti.

## 6. Maintainability (qo'llab-quvvatlash qulayligi)
Kodni o'zgartirish, tuzatish osonmi?

- Kod modullarga bo'lingan: `routerlar/` (API), `suhbat/` (chatbot), `services.py` (biznes qoidalar), frontendda `js/umumiy/` (5 modul). Batafsil: `08-modullar.md`.
- **124 ta avtomatik test** (`backend/tests/`) va brauzerda 189 ta tekshiruv (`frontend/tests/sayt_testi.js`) — hammasi o'tadi (10-dekabr).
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
    (`frontend/funksiyalar/uygotish.mjs`) har 10 daqiqada (06:40–23:00) serverni uyg'otib turadi.
  - Neon bazasi uxlaganda eski ulanishlar uzilib, keyingi so'rov **500 xato** berardi (brauzerda "CORS xatosi").
    Endi `pool_pre_ping=True` (`database.py`) — ulanish ishlatishdan oldin tekshiriladi. Haqiqiy PostgreSQL'da sinaldi:
    eski kod — 500, yangi kod — 200.
