# 6. Fayllar xaritasi — qaysi fayl nima uchun?

Ustoz "bu qism qayerda?" deb so'rasa, shu jadvaldan toping. Har bir faylning yuqorisida ham o'zining izohi yozilgan.

## Backend (`backend/`) — server, Python (FastAPI)
| Fayl | Nima haqida | Savol bo'lsa nima deysiz |
|---|---|---|
| `main.py` | Kirish nuqtasi: ilovani yig'adi, routerlarni ulaydi (kichik fayl) | "Server shu yerdan boshlanadi" |
| `routerlar/mehmonxona.py` | Mehmonxona profili, xonalar, bron qilish/ko'rish/o'zgartirish/bekor qilish, xona sharhlari | "Bron qilish shu yerda" |
| `routerlar/yordamchi_ai.py` | AI chat va AI qidiruv manzillari | "AI API'si" |
| `routerlar/admin.py` | Admin paneli (kalit bilan) | |
| `models.py` | Baza jadvallari: `Room`, `Booking`, `Review`, `GuestNote` (xodimning mehmon haqidagi izohi) + indekslar | "Baza tuzilishi shu yerda" |
| `schemas.py` | Kiruvchi/chiquvchi ma'lumot shakli va tekshiruvi (Pydantic) | "Noto'g'ri ma'lumotni shu yer to'xtatadi" |
| `services.py` | Qoidalar: band-bo'shlik (`peak_occupancy`), narx, reyting, xonalarni saralash | "Biznes mantiq" |
| `ai.py` | AI: Groq (gpt-oss-120b, limitda gpt-oss-20b) yoki Hugging Face; matndan filtr ajratish, sharh kayfiyati | "AI xizmatiga ulanish shu faylda" |
| `chatbot.py` | Suhbat modulining **interfeysi**: boshqa fayllar `suhbat/` ga faqat shu fayl orqali murojaat qiladi | "Modulning tashqi eshigi" |
| `suhbat/` (8 fayl) | Suhbat mexanizmi (AI yo'q paytda ham): `matn`, `tillar`, `xonalar`, `mavzular`, `tahlil`, `rasmlar`, `joylashuv`, `javob` | "Chat qanday javob beradi" |
| `hotel_info.py` | Mehmonxona ma'lumoti: bino, qavatlar, favvora, valet, xodimlar, qulayliklar, hujjatlar | "Yagona ma'lumot manbai" |
| `seed.py` | Boshlang'ich 8 xona turi (84 xona) va sharhlar | "Baza bo'sh bo'lsa to'ldiradi" |
| `sozlamalar.py` | Barcha sozlamalar va chegaralar (.env dan o'qiladi) | "Sozlamalar bir joyda" |
| `himoya.py` | Admin kaliti, tezlik cheklovi, qo'sh bronga qarshi qulf | "Himoya shu yerda" |
| `umumiy.py` | Bron kodi, bronni email + kod bilan topish | |
| `baza_tayyorlash.py` | Server yonganda: jadvallar va boshlang'ich ma'lumot | "Baza qanday tayyorlanadi" |
| `database.py` | Bazaga ulanish (SQLite lokal, PostgreSQL bulutda (Neon)) | "Baza qaysi? — shu yerda almashadi" |
| `benchmark.py` | Tezlik o'lchash (150 xona, 3000 bron) | "Tezlikni shunday o'lchadik" |
| `BU_YERDA_NIMA.md` | Backend xaritasi (yangi odam uchun) | |
| `tests/` | `conftest.py` (toza vaqtinchalik baza) va `test_api.py` (124 test) | "Tizim ishlashini shunday tekshirdik" |
| `requirements.txt`, `requirements-dev.txt`, `Procfile`, `.env.example` | Kutubxonalar, Render ishga tushirish buyrug'i, maxfiy sozlamalar namunasi | "Parollar kodda emas" |

## Frontend (`frontend/`) — sayt, HTML + CSS + JavaScript
| Fayl | Nima haqida |
|---|---|
| `index.html` + `js/bosh.js` | Bosh sahifa: qidiruv, AI qidiruv, mashhur xonalar, bo'limlarga havolalar |
| `xonalar.html` + `js/xonalar.js` | Xonalar: filtrlar, "Kimlar uchun?", saralash, AI qidiruv |
| `bino.html` + `js/bino.js` | Bino: qavatlar kesimi, qavat ma'lumoti, kirish, balkondan ko'rinish |
| `kutib-olish.html` + `js/kutib-olish.js` | Kutib olish: 5 bosqich, valet, xodimlar formasi |
| `qulayliklar.html` + `js/qulayliklar.js` | Qulayliklar va xizmatlar |
| `suratlar.html` + `js/suratlar.js` | Galereya va katta ko'rish oynasi |
| `manzil.html` + `js/manzil.js` | Xarita, aloqa, masofalar |
| `qoidalar.html` + `js/qoidalar.js` | Bron uchun hujjatlar va shartlar |
| `bronlarim.html` + `js/bronlarim.js` | Bronni ko'rish, o'zgartirish, bekor qilish |
| `admin.html` + `js/admin.js` | Admin panel |
| `404.html` | "Sahifa topilmadi" |
| `js/umumiy/yordamchi.js` | Hamma sahifada: `$`, `esc`, belgilar, sana funksiyalari, `kichikSurat()` (kartochka uchun kichik surat) |
| `js/umumiy/aloqa.js` | Hamma sahifada: `api()` (backend bilan aloqa), xonalar ro'yxati, "server uyg'onmoqda" belgisi |
| `js/umumiy/sahifa.js` | Hamma sahifada: menyu, "tepaga" tugmasi, pastki qism, AI holati |
| `js/umumiy/chat.js` | Hamma sahifada: AI chat oynasi |
| `js/umumiy/xlsx.js` | Admin panel: mehmonlar ro'yxatini Excel (.xlsx) faylga aylantiradi (tashqi kutubxonasiz) |
| `js/xona.js` | Xona kartasi va xona oynasi: suratlar, bron formasi (tekshiruv, narx), sharhlar |
| `style.css` | Butun saytning ko'rinishi (ranglar, sahifalar, telefon/planshet moslashuvi) |
| `config.js` | Backend manzili (deploydan keyin shu yer o'zgaradi) |
| `netlify.toml` | Netlify sozlamasi: kesh, xavfsizlik sarlavhalari, kichik suratlar qoidasi (`?w=` → Image CDN, WebP) |
| `funksiyalar/uygotish.mjs` | Netlify rejali funksiyasi: har 10 daqiqada (06:40–23:00) Render serverini uyg'otib turadi |
| `robots.txt`, `sitemap.xml` | Qidiruv tizimlari uchun |
| `img/` | Suratlar mavzu bo'yicha papkalarda: `bino/`, `lobbi/`, `yolak/`, `restoran/`, `zallar/`, `xonalar/`, `hammom/`, `balkon/`, `xiyobon/` ... |
| `tests/sayt_testi.js` | Sayt testi haqiqiy brauzerda (Playwright): 3 o'lcham + 320px va 1366px, 189 tekshiruv |

## Ma'lumot qayerdan qayerga oqadi?
```
seed.py ──► baza (hotel.db) ──► routerlar/ (API) ◄── hotel_info.py (bazaga yozilmaydi, API to'g'ridan-to'g'ri oladi)
                                   routerlar/ (API) ──► js/umumiy/aloqa.js api() ──► js/<sahifa>.js ──► <sahifa>.html
                                    ▲                │
                          services.py (qoidalar)     └──► ai.py (Groq / zaxira: chatbot.py -> suhbat/)
```
