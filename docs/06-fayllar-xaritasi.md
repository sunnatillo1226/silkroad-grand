# 6. Fayllar xaritasi — qaysi fayl nima uchun?

Ustoz "bu qism qayerda?" deb so'rasa, shu jadvaldan toping. Har bir faylning yuqorisida ham o'zining izohi yozilgan.

## Backend (`backend/`) — server, Python (FastAPI)
| Fayl | Nima haqida | Savol bo'lsa nima deysiz |
|---|---|---|
| `main.py` | Kirish nuqtasi: ilovani yig'adi, routerlarni ulaydi (kichik fayl) | "Server shu yerdan boshlanadi" |
| `routerlar/mehmonxona.py` | Mehmonxona profili, xonalar, bron qilish/ko'rish/o'zgartirish/bekor qilish, xona sharhlari | "Bron qilish shu yerda" |
| `routerlar/yordamchi_ai.py` | AI chat va AI qidiruv manzillari | "AI API'si" |
| `routerlar/admin.py` | Admin paneli (kalit bilan) | |
| `models.py` | Baza jadvallari: `Room`, `Booking`, `Review` + indekslar | "Baza tuzilishi shu yerda" |
| `schemas.py` | Kiruvchi/chiquvchi ma'lumot shakli va tekshiruvi (Pydantic) | "Noto'g'ri ma'lumotni shu yer to'xtatadi" |
| `services.py` | Qoidalar: band-bo'shlik (`peak_occupancy`), narx, reyting, xonalarni saralash | "Biznes mantiq" |
| `ai.py` | AI: Hugging Face chat, matndan filtr ajratish, sharh kayfiyati | "Hugging Face shu faylda" |
| `chatbot.py` | Suhbat mexanizmi (AI yo'q paytda ham): til, mavzu, xona, tavsiya, takliflar | "Chat qanday javob beradi" |
| `hotel_info.py` | Mehmonxona ma'lumoti: bino, qavatlar, favvora, valet, xodimlar, qulayliklar, hujjatlar | "Yagona ma'lumot manbai" |
| `seed.py` | Boshlang'ich 8 xona turi (84 xona) va sharhlar | "Baza bo'sh bo'lsa to'ldiradi" |
| `sozlamalar.py` | Barcha sozlamalar va chegaralar (.env dan o'qiladi) | "Sozlamalar bir joyda" |
| `himoya.py` | Admin kaliti, tezlik cheklovi, qo'sh bronga qarshi qulf | "Himoya shu yerda" |
| `umumiy.py` | Bron kodi, bronni email + kod bilan topish | |
| `baza_tayyorlash.py` | Server yonganda: jadvallar va boshlang'ich ma'lumot | "Baza qanday tayyorlanadi" |
| `database.py` | Bazaga ulanish (SQLite lokal, PostgreSQL bulutda (Neon)) | "Baza qaysi? — shu yerda almashadi" |
| `benchmark.py` | Tezlik o'lchash (150 xona, 3000 bron) | "Tezlikni shunday o'lchadik" |
| `BU_YERDA_NIMA.md` | Backend xaritasi (yangi odam uchun) | |
| `tests/` | `conftest.py` (toza vaqtinchalik baza) va `test_api.py` (69 test) | "Tizim ishlashini shunday tekshirdik" |
| `requirements.txt`, `requirements-dev.txt`, `Procfile`, `.env.example` | Kutubxonalar, Render ishga tushirish buyrug'i, maxfiy sozlamalar namunasi | "Parollar kodda emas" |

## Frontend (`frontend/`) — sayt, HTML + CSS + JavaScript
| Fayl | Nima haqida |
|---|---|
| `index.html` | Sahifa: qidiruv, xonalar, bino va qavatlar, kutib olish xizmati, galereya, balkondan ko'rinish, xodimlar, joylashuv (xarita), hujjatlar, bronlarim, chat |
| `app.js` | Saytning barcha mantig'i (9 bo'lim, fayl boshida ro'yxati bor) |
| `style.css` | Barcha ko'rinish (ranglar, kartalar, mobil moslashuv, qulaylik) |
| `admin.html`, `admin.js` | Admin panel |
| `config.js` | Backend manzili (deploydan keyin shu yer o'zgaradi) |
| `netlify.toml` | Netlify sozlamasi: kesh va xavfsizlik sarlavhalari |
| `robots.txt`, `sitemap.xml` | Qidiruv tizimlari uchun |
| `img/` | Suratlar mavzu bo'yicha papkalarda: `bino/`, `lobbi/`, `yolak/`, `restoran/`, `zallar/`, `xonalar/`, `hammom/`, `balkon/`, `xiyobon/` ... |
| `tests/smoke.js` | Sayt testi (55 tekshiruv) |

## Ma'lumot qayerdan qayerga oqadi?
```
hotel_info.py + seed.py ──► baza (hotel.db) ──► routerlar/ (API) ──► app.js ──► index.html (ko'rinish)
                                    ▲                │
                          services.py (qoidalar)     └──► ai.py (Hugging Face / zaxira)
```
