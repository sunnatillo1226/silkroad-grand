# 10. Kod xaritasi: qaysi funksiya qayerda

Loyiha bo'yicha savollarga tez javob: **qaysi fayl, qaysi qator, nima qiladi**. Ma'lumot qayerda saqlanishi va AI qanday ishlashi ham shu yerda.

Kodni PyCharm'da oching. Faylni tez topish: `Ctrl+Shift+N` (fayl nomi), qatorga o'tish: `Ctrl+G`.

---

## 1. Kod xaritasi (savol → fayl → qator)

| Savol | Fayl | Qator | Nima qiladi |
|---|---|---|---|
| Baza qayerda? | `backend/database.py` | 15, 31 | `DATABASE_URL`: lokalda SQLite (`hotel.db`), internetda Neon PostgreSQL. `engine` — bazaga ulanish |
| Jadvallar qayerda? | `backend/models.py` | 21, 46, 80, 90 | `Room` (xona turlari), `Booking` (bronlar), `GuestNote` (xodim izohi), `Review` (sharhlar) — 4 ta jadval |
| Xonalar qayerdan keladi? | `backend/seed.py` | 17, 87, 111 | `ROOMS` — boshlang'ich ma'lumot. `seed_if_empty` baza bo'sh bo'lsa bir marta yozadi; `sync_room_display` nom, tavsif va suratlarni yangilaydi. Sayt xonalarni bazadan API orqali oladi |
| Xonalar ro'yxati API | `backend/routerlar/mehmonxona.py` | 76 | `GET /api/rooms` — sana va mehmonlar soni bo'yicha filtr, har xonaga "Bo'sh/Band" |
| Xona band yoki bo'shligi | `backend/services.py` | 30, 91 | `peak_occupancy` — eng band kechani sanaydi; `is_room_available` — shu turdagi xona qolganmi |
| Narx hisobi | `backend/services.py` | 103, 112 | `calc_total` — kechalar × (narx + qo'shimcha karavot). Deluxe'da 3-mehmon uchun 15$/kecha |
| Saytda xonalar va filtr | `frontend/js/xonalar.js` | 38, 69 | `yukla()` API'dan xonalarni oladi; filtr formasi |
| AI qidiruv (sayt tomoni) | `frontend/js/xonalar.js` | 106 | `aiQidir(matn)` — matnni `POST /api/ai/recommend` ga yuboradi |
| AI qidiruv (server) | `backend/routerlar/yordamchi_ai.py` | 32 | `ai_recommend` — AI'dan filtr oladi, keyin xonalarni saralaydi |
| AI matnni qanday tushunadi? | `backend/ai.py` | 293, 331 | `parse_request` — Groq modelidan JSON filtr so'raydi; `parse_request_fallback` — AI ishlamasa so'z va raqamlarni o'zi ajratadi |
| Xonalar qanday saralanadi? | `backend/services.py` | 196 | `rank_rooms` — har xonaga ball: sig'im, narx, tur, kim uchunligi; so'ralgan qulaylik (jakuzi, balkon) bor xonalar birinchi |
| Bron formasi (sayt) | `frontend/js/xona.js` | 309, 381 | `bronFormasiniUla` — forma va narx hisobi; 381 — "Bron qilish" bosilganda tekshirib, API'ga yuboradi |
| Forma tekshiruvi (server) | `backend/schemas.py` | 105–146 | `BookingCreate`: telefon majburiy (121), hujjat raqami (126), er-xotin bo'lsa nikoh guvohnomasi va kamida 2 mehmon (136) |
| Bron qoidalari (sana, 30 kecha, sig'im) | `backend/umumiy.py`, `backend/routerlar/mehmonxona.py` | 21; 136 | `check_dates`, `check_stay` |
| Bron serverga qayerda yoziladi? | `backend/routerlar/mehmonxona.py` | 143–179 | `create_booking`: tekshiradi, qulf qo'yadi (ikki kishi bir vaqtda bossa ham qo'sh bron bo'lmaydi), bazaga `commit` qiladi |
| SR-2026-00001 kodi qayerda yaratiladi? | `backend/umumiy.py` | 33 | `booking_code` — `SR-` + yil + bron raqami (5 xonali) |
| Bronlarim: kod bilan topish | `frontend/js/bronlarim.js` → `backend/routerlar/mehmonxona.py` | 92 → 182 | Email + bron kodi bilan topadi (faqat egasi ko'radi) |
| Bronni o'zgartirish | `backend/routerlar/mehmonxona.py` | 190 | `update_booking` — yangi sanalar band bo'lsa rad etadi, narxni qayta hisoblaydi |
| Bronni bekor qilish | `backend/routerlar/mehmonxona.py` | 274 | `cancel_booking` — status `cancelled` bo'ladi (o'chirilmaydi, tarix qoladi); kirish kuni o'tgan bronni resepshn hal qiladi |
| Kod yo'qolsa | `backend/routerlar/mehmonxona.py` | 260 | `recover_bookings` — email + hujjat raqami bilan topadi |
| Admin kaliti tekshiruvi | `backend/himoya.py` | 24 | `require_admin` — `X-Admin-Key` sarlavhasini tekshiradi |
| Tezlik cheklovi | `backend/himoya.py` | 47 | `client_ip` va `rate_limited` — bir IP va hamma birgalikda daqiqadagi so'rovlar soni |
| Xodimlar paneli (sayt) | `frontend/js/admin.js` | 33, 202, 239 | `yukla` — statistika va bronlar; `kodBilanTop` — QR/kod bo'yicha bron; `panelniOch` — kirish |
| Resepshn: keldi / ketdi | `backend/routerlar/admin.py` | 106, 125 | `admin_check_in`, `admin_check_out` |
| Mehmonlar bazasi | `backend/routerlar/admin.py` | 143, 175, 188 | Bronlardan email bo'yicha yig'adi; izoh `guest_notes` jadvaliga yoziladi |
| Sayt backend bilan qanday gaplashadi? | `frontend/js/umumiy/aloqa.js`, `frontend/config.js` | 13 | `api()` — barcha `fetch` so'rovlari shu yerdan; `config.js` — backend manzili |
| AI chatga nima beriladi? | `backend/ai.py`, `backend/hotel_info.py` | 170; 464 | `build_system_prompt` — qoidalar + mehmonxona ma'lumoti (asosiy bo'limlar va savolga tegishli bo'limlar) + xonalar ro'yxati |
| Chatda jami narx kim hisoblaydi? | `backend/suhbat/xonalar.py`, `backend/suhbat/javob.py` | — | `total_price_answer`, `exact_total`: "Deluxe 3 kishi 2 kecha jami qancha?" savolini AI emas, kod hisoblaydi (qo'shimcha karavot bilan) |
| Sharh kayfiyati | `backend/ai.py` | 417 | AI ishlamasa `_sentiment_fallback`: ijobiy/salbiy so'zlar, inkor ("yaxshi emas", "tozalanmagan") |

---

## 2. Ma'lumot qayerda saqlanadi

| Ma'lumot | Qayerda | Qanday o'zgaradi |
|---|---|---|
| Bronlar, sharhlar, xodim izohlari | **Server bazasi**: internetda Neon PostgreSQL, lokalda SQLite (`backend/hotel.db`) | Sayt orqali (API) |
| Xona turlari (narx, soni) | Server bazasi, `rooms` jadvali | Birinchi ishga tushishda `seed.py` dan yoziladi; keyin bazada (SQL bilan) |
| Xona nomi, tavsifi, suratlari | Bazada, lekin manbasi `seed.py` | Server har yonganda `sync_room_display` bazaga ko'chiradi |
| Mehmonxona matnlari (bino, qavatlar, qoidalar, galereya) | `backend/hotel_info.py` — o'zgarmaydigan tavsif | Bazaga yozilmaydi, `GET /api/hotel` orqali saytga va AI'ga beriladi |
| Bron kodi, ism/email/telefon | Brauzerning `localStorage` — faqat mehmon "eslab qol" belgisini qo'ysa | Mehmon qulayligi uchun eslatma; asl bron baribir serverda |
| Chat tarixi, admin kaliti | `sessionStorage` — oyna yopilsa o'chadi. Admin kaliti "Shu qurilmada eslab qolish" belgilansa `localStorage`'da | — |

**"F5 bossam bron o'chadimi?"** — Yo'q. Bron serverdagi PostgreSQL bazasiga yoziladi (`create_booking` ichida `db.commit()`). Boshqa telefondan ham email + kod bilan ochiladi.

---

## 3. AI so'rovlari (jonli serverda sinalgan)

| Yozing | AI tushungan narsa | Birinchi natija |
|---|---|---|
| `Oilam bilan 4 kishimiz, 2 ta bola bor` | 4 mehmon, oila uchun | Oilaviy xona, 130$ |
| `Ikki kishi, balkonli, 120 dollargacha` | 2 mehmon, ≤120$, balkon, juftlik | Deluxe — balkonli, 95$ |
| `Yolg'iz o'zim, arzon xona kerak` | yakka mehmon | Standart yakka xona, 55$ |
| `Nogironlar aravachasi uchun qulay xona` | moslashgan xona | Moslashgan xona, 70$ |

Sayt "AI tushundi: ..." deb nimani tushunganini ko'rsatadi. Javobda `source: ai` — haqiqiy model (Groq, `gpt-oss-120b`) ishladi; `source: fallback` — zaxira algoritmi ishladi (AI uzilsa ham sayt to'xtamaydi).

Ishlash tartibi: gap Groq modeliga yuboriladi → model JSON filtr qaytaradi (`ai.py` 293) → backend shu filtr bo'yicha bazadagi xonalarni ball bilan saralaydi (`services.py` 196). Model ishlamasa yoki limitga urilsa — `parse_request_fallback` (331).

**Cheklov:** Groq'ning bepul tarifida har model daqiqasiga 8 000 token qabul qiladi. Shuning uchun juda tez ketma-ket savollarda ba'zi javoblarni zaxira rejim beradi — bu xato emas, tizim to'xtamasligi uchun ataylab qilingan.

---

## 4. To'liq zanjir (namoyish tartibi)

1. Xonalar → sana va 2 mehmon → xona → bron (hujjat, telefon; "er-xotin" belgilansa nikoh guvohnomasi so'raladi).
2. SR-2026-… kodi va QR-kod chiqadi.
3. Bronlarim'da email + kod bilan topish.
4. Admin panelda shu bron ko'rinadi (resepshnda QR-kod bilan topiladi).
5. F5 — bron o'chmaydi.

---

## 5. Tez-tez beriladigan savollar

| Savol | Javob |
|---|---|
| Nega ikki xil xizmat (Netlify, Render)? | Frontend — statik fayllar, Netlify'da tez; backend Python — Render'da ishlaydi. Ular JSON orqali gaplashadi (3 qatlamli arxitektura, `docs/02`) |
| Bir xonani ikki kishi bir vaqtda bron qilsa-chi? | `create_booking` ichida qulf (`BOOKING_LOCK` + `with_for_update`), test: `test_parallel_bookings_never_exceed_room_quantity` |
| Pasport raqami xavfsizmi? | API faqat niqoblangan ko'rinishini (`••••567`) qaytaradi. O'quv loyihasida faqat namunaviy raqamlar ishlatiladi; haqiqiy xizmatda shifrlash kerak |
| Nikoh guvohnomasi qonun talabimi? | Yo'q — bu loyihada belgilangan namunaviy mehmonxona qoidasi |
| Testlar bormi? | 126 ta backend testi (`pytest`), 189 ta brauzer tekshiruvi (Playwright: telefon 320–390px, planshet, noutbuk 1366px, kompyuter), tezlik testi `backend/benchmark.py` |
| Telefon raqami, email nega namunaviy? | Mehmonxona namunaviy (o'quv); har sahifa pastida yozilgan |
| Nega domen `amor-grand-hotel`? | Netlify'dagi loyiha nomi; brend nomi — Silk Road Grand |
| To'lov bormi? | Yo'q, ataylab qo'shilmagan (talablar 1.6-bo'lim): to'lov joylashish paytida olinadi |
