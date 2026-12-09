# 10. Himoya uchun kod xaritasi va ssenariy

Domla nimani tekshiradi: har bir tugma ishlaydimi, sarlavha ichidagi funksiyaga mosmi, ma'lumot qayerda saqlanadi, talaba o'z kodini topib, tushuntira oladimi. Bu sahifa shu savollarga tayyor javob: **qaysi fayl, qaysi qator, nima qiladi**.

Kodni PyCharm'da oching. Faylni tez topish: `Ctrl+Shift+N` (fayl nomi), qatorga o'tish: `Ctrl+G`.

---

## 1. Kod xaritasi (domla savoli → fayl → qator)

| Domla savoli | Fayl | Qator | Nima qiladi |
|---|---|---|---|
| Baza qayerda? | `backend/database.py` | 15, 31 | `DATABASE_URL`: lokalda SQLite (`hotel.db`), internetda Neon PostgreSQL. `engine` — bazaga ulanish |
| Jadvallar qayerda? | `backend/models.py` | 21, 46, 80, 90 | `Room` (xona turlari), `Booking` (bronlar), `GuestNote` (xodim izohi), `Review` (sharhlar) — 4 ta jadval |
| Xonalar qayerdan keladi? Kod ichiga yozilganmi? | `backend/seed.py` | 17, 87 | `ROOMS` — faqat **boshlang'ich** ma'lumot. `seed_if_empty` baza bo'sh bo'lsa bir marta bazaga yozadi. Sayt xonalarni bazadan API orqali oladi |
| Xonalar ro'yxati API | `backend/routerlar/mehmonxona.py` | 76–77 | `GET /api/rooms` — sana va mehmonlar soni bo'yicha filtr, har xonaga "Bo'sh/Band" |
| Xona band yoki bo'shligi | `backend/services.py` | 30, 91 | `peak_occupancy` — eng band kechani sanaydi; `is_room_available` — shu turdagi xona qolganmi |
| Narx hisobi | `backend/services.py` | 100 | `calc_total` — kecha soni × narx |
| Saytda xonalar va filtr | `frontend/js/xonalar.js` | 38, 69 | `yukla()` API'dan xonalarni oladi; filtr formasi |
| AI qidiruv (sayt tomoni) | `frontend/js/xonalar.js` | 106 | `aiQidir(matn)` — matnni `POST /api/ai/recommend` ga yuboradi |
| AI qidiruv (server) | `backend/routerlar/yordamchi_ai.py` | 32–33 | `ai_recommend` — AI'dan filtr oladi, keyin xonalarni saralaydi |
| AI matnni qanday tushunadi? | `backend/ai.py` | 281, 319 | `parse_request` — Groq modelidan JSON filtr so'raydi; `parse_request_fallback` — AI ishlamasa so'z va raqamlarni o'zi ajratadi |
| Xonalar qanday saralanadi? | `backend/services.py` | 180 | `rank_rooms` — har xonaga ball: sig'im, narx, qulayliklar, kim uchunligi |
| Bron formasi (sayt) | `frontend/js/xona.js` | 306, 372 | `bronFormasiniUla` — forma; 372 — "Bron qilish" bosilganda tekshirib, API'ga yuboradi |
| Forma tekshiruvi (server) | `backend/schemas.py` | 91–129 | `BookingCreate`: telefon majburiy (106), hujjat raqami (111), er-xotin bo'lsa nikoh guvohnomasi va kamida 2 mehmon (121) |
| Bron qoidalari (sana, 30 kecha, sig'im) | `backend/umumiy.py`, `backend/routerlar/mehmonxona.py` | 21; 132 | `check_dates`, `check_stay` |
| Bron serverga qayerda yoziladi? | `backend/routerlar/mehmonxona.py` | 139–176 | `create_booking`: tekshiradi, qulf qo'yadi (ikki kishi bir vaqtda bossa ham qo'sh bron bo'lmaydi), bazaga `commit` qiladi |
| SR-2026-00001 kodi qayerda yaratiladi? | `backend/umumiy.py` | 33–35 | `booking_code` — `SR-` + yil + bron raqami (5 xonali) |
| Bronlarim: kod bilan topish | `frontend/js/bronlarim.js` → `backend/routerlar/mehmonxona.py` | 91 → 178–179 | Email + bron kodi bilan topadi (faqat egasi ko'radi) |
| Bronni o'zgartirish | `backend/routerlar/mehmonxona.py` | 186 | `update_booking` — yangi sanalar band bo'lsa rad etadi |
| Bronni bekor qilish | `backend/routerlar/mehmonxona.py` | 270–271 | `cancel_booking` — status `cancelled` bo'ladi (o'chirilmaydi, tarix qoladi) |
| Kod yo'qolsa | `backend/routerlar/mehmonxona.py` | 256–257 | `recover_bookings` — email + hujjat raqami bilan topadi |
| Admin kaliti tekshiruvi | `backend/himoya.py` | 24 | `require_admin` — `X-Admin-Key` sarlavhasini tekshiradi |
| Xodimlar paneli (sayt) | `frontend/js/admin.js` | 33, 208, 245 | `yukla` — statistika va bronlar; `kodBilanTop` — QR/kod bo'yicha bron; `panelniOch` — kirish |
| Resepshn: keldi / ketdi | `backend/routerlar/admin.py` | 106, 125 | `admin_check_in`, `admin_check_out` |
| Mehmonlar bazasi | `backend/routerlar/admin.py` | 143, 175, 188 | Bronlardan email bo'yicha yig'adi; izoh `guest_notes` jadvaliga yoziladi |
| Sayt backend bilan qanday gaplashadi? | `frontend/js/umumiy/aloqa.js`, `frontend/config.js` | 13 | `api()` — barcha `fetch` so'rovlari shu yerdan; `config.js` — backend manzili |

---

## 2. Ma'lumot qayerda saqlanadi (eng ko'p beriladigan savol)

| Ma'lumot | Qayerda | Isbot |
|---|---|---|
| Xona turlari, bronlar, sharhlar, xodim izohlari | **Server bazasi**: internetda Neon PostgreSQL, lokalda SQLite (`backend/hotel.db`) | `database.py` 15-qator; Render → Environment → `DATABASE_URL` |
| Mehmonxona matnlari (bino, qavatlar, qoidalar, suratlar ro'yxati) | `backend/hotel_info.py` — o'zgarmaydigan ma'lumot | `GET /api/hotel` orqali saytga beriladi |
| Bron kodi, ism/email/telefon (mehmon roziligi bilan) | Brauzerning `localStorage` — faqat **eslatma**, baza emas | `aloqa.js` 103–116 |
| Chat tarixi, admin kaliti | `sessionStorage` — oyna yopilsa o'chadi. Admin kaliti "Shu qurilmada eslab qolish" belgilansa `localStorage`'da | `chat.js` 9; `admin.js` 8 |

**Domla "F5 bossam bron o'chadimi?" desa:** "Yo'q. Bron serverdagi PostgreSQL bazasiga yoziladi (`create_booking`, `db.commit()`). Hatto boshqa telefondan ham email + kod bilan ochiladi." — buni ko'rsating: bron qiling → F5 → Bronlarim'da toping → boshqa qurilmada ham oching.

**Diqqat:** Gemini "bronlarni localStorage'da saqlang va uni baza deb ayting" degan maslahat bergan. Bu loyihaga **to'g'ri kelmaydi**: bizda haqiqiy server bazasi bor. localStorage'ni baza deb aytmang.

---

## 3. Himoyada ko'rsatiladigan AI so'rovlari (jonli serverda sinab ko'rilgan)

| Yozing | AI tushungan narsa | Birinchi natija |
|---|---|---|
| `Oilam bilan 4 kishimiz, 2 ta bola bor` | 4 mehmon, oila uchun | Oilaviy xona, 130$ |
| `Ikki kishi, balkonli, 120 dollargacha` | 2 mehmon, ≤120$, balkon, juftlik | Deluxe — balkonli, 95$ |
| `Yolg'iz o'zim, arzon xona kerak` | yakka mehmon | Standart yakka xona, 55$ |
| `Nogironlar aravachasi uchun qulay xona` | moslashgan xona | Moslashgan xona, 70$ |

Sayt "AI tushundi: ..." deb nimani tushunganini ko'rsatadi. Javobda `source: ai` — haqiqiy model (Groq) ishladi; `source: fallback` — zaxira algoritmi ishladi (AI uzilsa ham sayt to'xtamaydi).

"Bu haqiqiy AI'mi?" savoliga: "Ha. Tabiiy tildagi gapni Groq'dagi `gpt-oss-120b` modeli JSON filtrga aylantiradi (`ai.py` 281). Keyin backend shu filtr bo'yicha bazadagi xonalarni ball bilan saralaydi (`services.py` 180). Model ishlamasa — `parse_request_fallback` (319)."

---

## 4. 3 daqiqalik ssenariy

1. **Maqsad (20 s):** "Silk Road Grand — Toshkentdagi namunaviy 4 yulduzli mehmonxona uchun onlayn bron tizimi. Mehmon uchun sayt, xodimlar uchun admin panel va resepshn bor. Frontend — HTML/CSS/JS (Netlify), backend — Python FastAPI (Render), baza — PostgreSQL (Neon), AI — Groq."
2. **To'liq zanjir (90 s):** Xonalar → sana va 2 mehmon → xona → bron (hujjat, telefon; "er-xotin" belgilansa nikoh guvohnomasi so'raladi) → SR-2026-… kodi va QR → Bronlarim'da email + kod bilan topish → admin panelda shu bron → F5: o'chmagan.
3. **AI (30 s):** yuqoridagi 1-so'rovni yozing, "AI tushundi" qatorini ko'rsating.
4. **Kod (40 s):** PyCharm'da `models.py` (jadvallar) → `routerlar/mehmonxona.py` 139 (`create_booking`) → `umumiy.py` 33 (`booking_code`).

---

## 5. Ehtimoliy savollar va qisqa javoblar

| Savol | Javob |
|---|---|
| Nega ikki xil sayt (Netlify, Render)? | Frontend — statik fayllar, Netlify'da tez; backend Python — Render'da ishlaydi. Ular JSON orqali gaplashadi (3 qatlamli arxitektura, `docs/02`) |
| Bir xonani ikki kishi bir vaqtda bron qilsa-chi? | `create_booking` ichida qulf (`BOOKING_LOCK` + `with_for_update`), test: `test_parallel_bookings_never_exceed_room_quantity` |
| Pasport raqami xavfsizmi? | API faqat niqoblangan ko'rinishini (`••••567`) qaytaradi. O'quv loyihasida faqat namunaviy raqamlar ishlatiladi; haqiqiy xizmatda shifrlash kerak |
| Nikoh guvohnomasi qonun talabimi? | Yo'q — bu loyihada belgilangan namunaviy mehmonxona qoidasi |
| Testlar bormi? | 108 ta backend testi (`pytest`), 161 ta brauzer tekshiruvi (Playwright), tezlik testi `backend/benchmark.py` |
| Nechta prompt yozgansiz? / AI yozib berganmi? | Halol ayting: AI yordamchidan foydalandim, lekin har modulni o'zim tekshirdim va tushuntira olaman — so'ng kod xaritasidan istalgan faylni ochib ko'rsating |
| Telefon raqami, email nega namunaviy? | Mehmonxona namunaviy (o'quv); har sahifa pastida yozilgan |
| Nega domen `amor-grand-hotel`? | Netlify'dagi loyiha nomi; brend nomi — Silk Road Grand. Xohlansa Netlify'da nomni o'zgartirish mumkin |
| To'lov bormi? | Yo'q, ataylab qo'shilmagan (talablar 1.6-bo'lim). Bor deb aytmang |
