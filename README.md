# Silk Road Grand Hotel — AI bilan xona bron qilish tizimi

> Bu — **mustaqil loyiha**: o'z backend'i, o'z bazasi va o'z sayti bor. Mehmonxonalar katalogi (IpakYo'li platformasi) alohida loyiha.

**Jonli sayt:** https://amor-grand-hotel.netlify.app · **Backend (API):** https://silkroad-grand.onrender.com/api/health · Baza: Neon (PostgreSQL), loyiha `silkroad-grand`.

Mehmonxona xonalarini onlayn bron qilish sayti. Sun'iy intellekt (Groq orqali ochiq `gpt-oss` modellari) 3 joyda ishlaydi.

## 1. Loyiha nima qiladi?

**Mehmon uchun:**
- Sana, mehmonlar soni va xona turi bo'yicha bo'sh xonalarni qidirish
- **AI qidiruv:** "Oilam bilan 4 kishi, balkonli xona kerak, 160$ gacha" deb oddiy gap yozsa, AI shuni tushunib, mos xonalarni topadi
- **Bino (haqiqiy suratlar):** 9 qavat, favvorali kirish, yer osti avtoturargoh. **Qavatlar toifalar bo'yicha ajratilgan** (3-qavat — faqat oilalar, 4 — yakka mehmonlar, 5–6 — juftliklar, 7 — do'stlar, 8 — Deluxe, 9 — Suite, 2 — moslashgan xonalar); qavatni bossangiz, u yerda nima borligi chiqadi
- **Kutib olish xizmati** (5 bosqich, suratlar bilan), **suratlar galereyasi** (lobby, yo'lak, restoran, oshxona, zal, yashil hudud, xiyobon), **balkondan ko'rinish** (chapda teleminora, o'ngda xiyobon), **xarita** (OpenStreetMap) va koordinatalardan hisoblangan masofalar
- Har bir xona turida **ko'p surat** (yotoqxona, hammom/dush, balkon, yo'lak)
- **Xodimlar va forma**, valet xizmati (mashinani olib borish va olib kelish)
- **"Kimlar uchun?"** filtri: yolg'iz, er-xotin, do'stlar, oila, biznes, nogironligi bo'lgan mehmonlar, VIP
- Mehmonxona haqida: bino tuzilishi, joylashuv, qulayliklar, avtoturargoh, **bron uchun hujjatlar** (bronda pasport/ID turi va raqami majburiy; er-xotinlardan nikoh guvohnomasi raqami so'raladi)
- Xonani bron qilish: har kartada "N ta bo'sh" belgisi, xona oynasida **bandlik kalendari** (4 oy oldinga: yashil — bo'sh, sariq — oz qoldi, qizil — band; kunni bosib sana tanlanadi) va sanani tanlaganda darhol "shu turdan N ta xona bo'sh" xabari
- **Bitta mehmon cheklovi:** bir xil email yoki hujjat raqami bilan bir xil sanalarga ko'pi bilan 3 ta xona, jami 5 ta faol bron (guruh — resepshn orqali; `.env` da `MAX_XONA_BIR_SANAGA`, `MAX_FAOL_BRON`)
- Bronda **telefon raqami majburiy** (resepshn mehmon bilan shu raqam orqali bog'lanadi)
- Bronni email + bron kodi orqali ko'rish, o'zgartirish (xona turi, sana, mehmonlar soni; **ism, email, telefon** — emaildagi xatoni bron boshlangandan keyin ham tuzatsa bo'ladi) va bekor qilish
- **Bron kodi va QR-kod yo'qolmasligi uchun:** bron shu qurilmada saqlanadi va «Bronlarim»da kodsiz ochiladi; ism, email, telefon keyingi bronda o'zi to'ladi (hujjat raqami saqlanmaydi); QR-kodni **rasm qilib saqlash**, **kalendarga qo'shish** (.ics, 1 kun oldin eslatadi) va ulashish; kod yo'qolsa — **email + hujjat raqami bilan tiklash** (Expedia, Hotels.com dagi "Find your booking" kabi)
- **AI chat yordamchi:** narx, nonushta, check-in vaqti va boshqa savollarga javob beradi. Ko'p tilli: AI yoqilganda (GROQ_API_KEY) istalgan tilda javob beradi, jumladan O'rta Osiyo tillari (qozoq, qirg'iz, tojik, turkman, qoraqalpoq, uyg'ur) va xitoy, arab, turk, nemis, fransuz, ispan, koreys, yapon, hind; "qozoq tilida javob ber" deyish kifoya. AI'siz zaxira rejimda to'liq javob uz/ru/en tillarida, qolganlarida shu tilda izoh + rus yoki ingliz tilidagi javob
- Sharh qoldirish — **AI sharh ijobiy yoki salbiy ekanini avtomatik aniqlaydi**

**Real hayotga yaqin qoidalar:** bron kodi (`SR-2026-00001`), shu turdagi barcha xonalar band bo'lsa bron qilib bo'lmaydi (lekin bir mehmon chiqqan kuni ikkinchisi kirishi mumkin), eng ko'pi 30 kecha, eng ko'pi 1 yil oldin, sig'imdan ko'p mehmon mumkin emas, bitta mehmon bir xil sanalarga ko'pi bilan 3 ta xona (emailni almashtirsa ham hujjat raqami bo'yicha taniladi).

**Google uchun (SEO):** har sahifada alohida sarlavha va tavsif, `canonical` havola, ijtimoiy tarmoqlar uchun ko'rinish (Open Graph, `img/ulashish.jpg`), `sitemap.xml`, `robots.txt`; admin, bronlarim va 404 sahifalari indekslanmaydi. Google Search Console tasdiqlash fayli: `frontend/google350fbbbc71c6b05c.html` (o'chirmang).

**Admin uchun** (`admin.html`): resepshn (QR-kod bilan mehmonni qabul qilish), **mehmonlar bazasi** (har bir mehmonning aloqa ma'lumotlari va bronlar tarixi, qidiruv, xodim izohi, Excel (.xlsx) yuklab olish), mehmon bilan bog'lanish tugmalari (qo'ng'iroq va SMS — telefonda to'g'ridan-to'g'ri, kompyuterda raqam nusxalanadi; WhatsApp tayyor salom matni bilan; Telegram; email va Gmail; raqamni nusxalash), bronlar soni, tushum, bugungi bandlik foizi, sharhlar kayfiyati, barcha bronlar ro'yxati.

**Sayt sahifalari** (har bo'lim alohida sahifa, hammasida bir xil menyu, pastki qism va AI chat):

| Sahifa | Nima bor |
|---|---|
| `index.html` — Bosh sahifa | Qidiruv (sana, mehmonlar), AI qidiruv, mehmonlar eng yuqori baholagan xonalar, bo'limlarga havolalar, qisqa ma'lumot |
| `xonalar.html` — Xonalar | Filtrlar, "Kimlar uchun?", AI qidiruv, saralash, xona oynasi (suratlar, ma'lumot, **bron qilish**, sharhlar) |
| `bino.html` — Bino | Qavatlar kesimi (bosiladi), har qavatda nima borligi, kirish va favvora, balkondan ko'rinish |
| `kutib-olish.html` — Kutib olish | 5 bosqich (suratlar bilan), valet xizmati, xodimlar va forma |
| `qulayliklar.html` — Qulayliklar | Restoran, avtoturargoh, zallar, oilalar va nogironligi bo'lgan mehmonlar uchun imkoniyatlar |
| `suratlar.html` — Suratlar | Bo'limlar bo'yicha galereya, katta ko'rish oynasi (← → tugmalari) |
| `manzil.html` — Manzil | OpenStreetMap xaritasi, aloqa, yaqin joylargacha masofa |
| `qoidalar.html` — Qoidalar | Bron uchun hujjatlar, check-in/check-out, bekor qilish shartlari |
| `bronlarim.html` — Bronlarim | Bronni email + kod bilan ko'rish, o'zgartirish (ism, email, telefon ham), bekor qilish; shu qurilmada saqlangan bronlar kodsiz ochiladi; kod yo'qolsa — email + hujjat raqami bilan tiklash; QR-kodni rasm qilib saqlash, kalendarga qo'shish, ulashish |

## 2. Texnologiyalar va nima uchun

| Qism | Texnologiya | Qayerda ishlaydi |
|---|---|---|
| Sayt (frontend) | HTML + CSS + JavaScript | **Netlify** |
| Server (backend) | Python **FastAPI** | **Render** |
| Baza | SQLAlchemy orqali: lokalda **SQLite**, bulutda **PostgreSQL** | **Neon** |
| Sun'iy intellekt | **Groq** API, OpenAI'ning ochiq modellari `gpt-oss-120b` va `gpt-oss-20b` (zaxira sifatida Hugging Face ham qo'llab-quvvatlanadi) | Groq |

Frontend va backend alohida joylarda turadi. Ular bir-biri bilan `fetch` orqali JSON almashadi (REST API).

## 3. Fayllar tuzilishi

```
silkroad-grand/
├── backend/                 ← server qismi
│   ├── main.py              ← kirish nuqtasi (kichik): ilovani yig'adi, routerlarni ulaydi
│   ├── routerlar/           ← API manzillar: mehmonxona (xonalar, bron, sharh), yordamchi_ai, admin
│   ├── BU_YERDA_NIMA.md     ← backend xaritasi: "nimani qayerda o'zgartiraman?"
│   ├── models.py            ← baza jadvallari (Room, Booking, Review, GuestNote)
│   ├── schemas.py           ← kiruvchi/chiquvchi ma'lumot shakli va tekshiruvi (Pydantic)
│   ├── services.py          ← qoidalar: band-bo'shligini tekshirish, narx hisoblash, xonalarni baholash
│   ├── ai.py                ← AI: Groq (yoki Hugging Face) chat, matndan filtr ajratish, sharh kayfiyati (+ zaxira rejim)
│   ├── chatbot.py           ← suhbat modulining INTERFEYSI (boshqa fayllar faqat shu orqali murojaat qiladi)
│   ├── suhbat/              ← suhbat mexanizmi, 8 modul: matn, tillar, xonalar, mavzular, tahlil, rasmlar, joylashuv, javob
│   ├── hotel_info.py        ← mehmonxona profili: bino, joylashuv, qulayliklar, hujjatlar (sayt va AI shundan oladi)
│   ├── seed.py              ← 8 xona turi (jami 84 xona) va 6 ta sharh
│   ├── sozlamalar.py        ← barcha sozlamalar bir joyda (.env dan)
│   ├── himoya.py            ← admin kaliti, tezlik cheklovi, qo'sh bron qulfi
│   ├── baza_tayyorlash.py   ← server yonganda: jadvallarni yaratish, boshlang'ich ma'lumot
│   ├── database.py          ← bazaga ulanish
│   ├── umumiy.py            ← bron kodi, bronni email + kod bilan topish
│   ├── tests/               ← avtomatik testlar (pytest, 126 ta)
│   ├── benchmark.py         ← tezlikni o'lchash skripti
│   ├── requirements.txt, requirements-dev.txt, Procfile, .env.example
└── frontend/                ← sayt qismi
    ├── index.html, xonalar.html, bino.html, kutib-olish.html, qulayliklar.html,
    │   suratlar.html, manzil.html, qoidalar.html, bronlarim.html, admin.html, 404.html   ← sahifalar
    ├── style.css            ← butun saytning ko'rinishi (ranglar, sahifalar, telefon/planshet moslashuvi)
    ├── js/
    │   ├── umumiy/          ← hamma sahifada ishlaydigan 4 modul: yordamchi.js, aloqa.js (api), sahifa.js (menyu, pastki qism), chat.js
    │   ├── xona.js          ← xona kartasi va xona oynasi: suratlar, bron formasi, sharhlar
    │   └── bosh.js, xonalar.js, bino.js, ... ← har sahifaning o'z fayli (nomi sahifa nomi bilan bir xil)
    ├── img/                 ← suratlar mavzu bo'yicha papkalarda: bino, lobbi, xonalar, hammom, restoran...
    ├── config.js            ← backend manzili (deploydan keyin o'zgartiriladi)
    ├── robots.txt, sitemap.xml
    ├── tests/sayt_testi.js  ← sayt testi haqiqiy brauzerda (3 o'lcham + 320px va 1366px, 189 tekshiruv)
    └── netlify.toml         ← Netlify sozlamasi (kesh va xavfsizlik sarlavhalari)
```

**`docs/`** papkasi — "Dasturiy injiniringga kirish" fani uchun hujjatlar:
`01-talablar.md` (SRS, jarayon modeli, xavflar) · `02-loyihalash.md` (arxitektura, use-case, ER, ketma-ketlik) · `03-test-hisoboti.md` · `04-samaradorlik-hisoboti.md` · `05-mehmonxona-standartlari.md` (xona turlari, standartlar, hujjatlar) · `06-fayllar-xaritasi.md` · `07-kengaytirish-qollanma.md` · `08-modullar.md` (modul fayllari, interfeys, qo'shimcha obyektlar) · `09-sifat-atributlari.md` (ISO 25010: 8 ta sifat atributi bo'yicha tekshiruv) · `10-himoya-kod-xaritasi.md` (kod xaritasi: qaysi funksiya qaysi fayl va qatorda, ma'lumot qayerda saqlanadi)

## 4. Lokal kompyuterda ishga tushirish

**Eng oson yo'l (PyCharm):** `main.py` ni oching va yashil ▶ (Run) tugmasini bosing — u kutubxonalarni o'zi o'rnatadi, backend (8000) va saytni (5500) yoqadi va brauzerda ochadi. To'xtatish: qizil ■. Quyida qo'lda bajarish yo'li:

**Birinchi terminal (backend):**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
Server `http://127.0.0.1:8000` da ishlaydi. Avtomatik hujjat: `http://127.0.0.1:8000/docs`.
Birinchi ishga tushganda baza (`hotel.db`) va xonalar o'zi yaratiladi.
> Eski versiyadan qolgan `hotel.db` bo'lsa, uni o'chiring (server shuni aytib to'xtaydi) — yangi baza o'zi yaratiladi.

**Ikkinchi terminal (frontend):**
```bash
cd frontend
python -m http.server 5500
```
Brauzerda oching: `http://localhost:5500`

**Haqiqiy AI'ni yoqish (ixtiyoriy):**
1. https://console.groq.com/keys da bepul kalit yarating (karta shart emas).
2. `backend/.env.example` faylini `.env` deb nusxalang va `GROQ_API_KEY=` dan keyin kalitni yozing.
   (Hugging Face PRO akkaunti bo'lsa, uning o'rniga `HF_TOKEN` ham ishlaydi.)
3. Serverni qayta ishga tushiring. Sayt pastida "AI faol" yozuvi chiqadi.

Kalit bo'lmasa yoki bepul limit tugasa ham sayt to'liq ishlaydi: AI o'rniga oddiy qoidalarga asoslangan **zaxira rejim** ishlaydi (chatda javob tagida "tayyor javob" yoziladi).

## 5. Testlar va tezlik

```bash
cd backend
pip install -r requirements-dev.txt
pytest -v              # 126 ta avtomatik test
python benchmark.py    # tezlik o'lchovi (150 xona, 3000 bron)
```
Sayt testi haqiqiy brauzerda (backend va sayt lokal ishlab turganda):
```bash
cd frontend/tests
npm install playwright && npx playwright install chromium
node sayt_testi.js
```
U har sahifani telefon (390px), planshet (820px) va kompyuter (1440px) o'lchamida ochadi va asosiy jarayonlarni bosib tekshiradi: qidiruv, bron, bronni o'zgartirish va bekor qilish, AI qidiruv, chat, galereya, menyu.

Tezlik uchun: ko'p so'rov bittaga birlashtirilgan (N+1 muammosi yo'q — `services.rooms_to_dicts`), bazada indekslar, gzip siqish.

## 6. Internetga chiqarish (deploy)

**Backend → Render (bepul server) + Neon (bepul PostgreSQL baza)**
1. Loyihani GitHub'ga yuklang (`.env` va `hotel.db` `.gitignore` da, yuklanmaydi).
2. neon.tech → yangi loyiha yarating, *Connect* oynasidan `postgresql://...` manzilini nusxalang (bu `DATABASE_URL`).
3. render.com → *New → Web Service* → GitHub repo'ni tanlang. **Root Directory = `backend`**, Build Command: `pip install -r requirements.txt`, Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`, tarif: *Free*.
4. *Environment* bo'limiga qo'shing: `DATABASE_URL` (Neon'dan), `ADMIN_KEY` (o'zingiz o'ylab topgan uzun parol), `PYTHON_VERSION=3.12.7`, `GROQ_API_KEY` (ixtiyoriy, AI uchun), `ALLOWED_ORIGINS` (Netlify manzili).
5. Deploy tugagach manzil chiqadi: `https://<nom>.onrender.com`. `/api/health` ni ochib tekshiring. (Bepul tarifda server 15 daqiqa ishlatilmasa uxlaydi, birinchi so'rov ~50 soniya kutadi.)

**Google'da chiqishi uchun (SEO)**
`frontend/robots.txt` va `frontend/sitemap.xml` ichidagi manzilni o'z Netlify manzilingizga almashtiring, so'ng search.google.com/search-console da saytni qo'shib, `sitemap.xml` ni yuboring.

**Frontend → Netlify**
1. `frontend/config.js` ichida `API_URL` ni Render manzilingizga almashtiring.
2. netlify.com → *Add new project* → GitHub'dan import qiling, **Base directory = `frontend`**, Build command bo'sh. Shunda har `git push` dan keyin sayt o'zi yangilanadi.
3. `frontend/netlify.toml` dagi `connect-src` ichida ham xuddi shu Render manzili turishi kerak.
4. Netlify bergan manzilni Render'dagi `ALLOWED_ORIGINS` ga yozing (CORS shuni talab qiladi).

## 7. Himoya uchun: ustoz berishi mumkin bo'lgan savollar

**Baza qaysi va nima uchun?**
SQLAlchemy ORM orqali ishlaydi. Lokalda SQLite (oddiy fayl, o'rnatish shart emas), bulutda PostgreSQL (Neon). Kod o'zgarmaydi, faqat `DATABASE_URL` o'zgaradi (`database.py`). 4 ta jadval: `rooms`, `bookings`, `reviews`, `guest_notes`. `bookings` va `reviews` jadvali `room_id` orqali `rooms` bilan bog'langan (foreign key); `guest_notes` — xodimning mehmon haqidagi izohi (email bo'yicha).

**Backend qaysi qism?**
`backend/` papkasi, FastAPI. `routerlar/` — so'rovlarni qabul qiladigan manzillar (mavzu bo'yicha bo'lingan), `main.py` ularni yig'adi. `services.py` — qoidalar (masalan, band-bo'shlik). `ai.py` — sun'iy intellekt. Shu bo'lishning sababi: har fayl bitta ishni qiladi, kodni topish va tushuntirish oson.

**Xona bandligi qanday tekshiriladi?**
Har xona turidan bir nechta bor (`quantity`). `services.py` → `peak_occupancy` so'ralgan sanalardagi har kecha uchun band xonalar sonini hisoblaydi (kesishish sharti: `eski.check_in < yangi.check_out` va `eski.check_out > yangi.check_in`). Eng band kechada `quantity − band > 0` bo'lsa, tur bo'sh. Bekor qilingan bronlar hisobga olinmaydi.

**AI qayerda ishlatilgan?** (`ai.py`)
1. `chat_answer` — chat. AI'ga muloqot qoidalari (foydalanuvchi tilida, qisqa, to'qimasdan, noaniq savolda aniqlashtirish, shaxsiy ma'lumot so'ramaslik), mehmonxona ma'lumoti va bazadagi xonalar ro'yxati beriladi, shuning uchun o'zidan narx to'qib chiqarmaydi.
2. `parse_request` — erkin matnni JSON filtrga aylantiradi (necha kishi, narx, tur, qulayliklar). So'ng `services.rank_rooms` har xonaga ball berib saralaydi.
3. `analyze_sentiment` — sharh kayfiyatini aniqlaydi (ijobiy / neytral / salbiy), admin panelda statistika chiqadi.

**AI ishlamay qolsa-chi?**
`ai_chat` avval `gpt-oss-120b` ga so'rov yuboradi; u daqiqalik limitga urilsa (429), `gpt-oss-20b` ga o'tadi. Ikkalasi ham ishlamasa `None` qaytaradi, dastur esa `chatbot.py` (suhbat moduli) ga o'tadi: u tilni aniqlaydi (o'zbek/rus/ingliz), savol mavzusini ball bilan tanlaydi, xona nomi aytilsa shu xona haqida javob beradi, "va qavati?" kabi qisqa savolda oldingi xonani eslaydi, "2 kishi, 100$ gacha" kabi talabda xona tavsiya qiladi va har javobdan keyin 3 ta keyingi savol tugmasini qaytaradi. Pasport/karta raqami yozilsa, uni AI'ga yubormaydi va ogohlantiradi. Sayt hech qachon AI sababli to'xtamaydi.

**Frontend backend bilan qanday gaplashadi?**
`js/umumiy/aloqa.js` dagi `api()` funksiyasi `fetch` bilan backendga so'rov yuboradi, backend JSON qaytaradi. Backend manzili `config.js` da turadi. Har sahifa o'z faylida (`js/xonalar.js`, `js/bino.js`...) shu `api()` dan foydalanadi.

**Xavfsizlik qanday?**
- Kiruvchi ma'lumot Pydantic bilan tekshiriladi (email shakli, sana, mehmonlar soni, reyting 1–5).
- SQLAlchemy parametrli so'rov ishlatadi, shuning uchun SQL injection xavfi yo'q.
- Saytda foydalanuvchi matni `esc()` funksiyasi orqali chiqariladi (XSS'dan himoya).
- Bronni ko'rish va bekor qilish uchun email VA bron kodi (SR-2026-00001) birga kerak: faqat emailni bilgan begona odam bronni ko'ra olmaydi.
- Telefon va hujjat raqami (pasport AB1234567, ID-karta, xalqaro pasport) shakli saytda ham, serverda ham tekshiriladi.
- Ikki kishi bir vaqtda oxirgi xonani bossa, faqat biri oladi (tekshirish va saqlash qulf ichida bajariladi, PostgreSQL'da `FOR UPDATE`).
- Tezlik chegarasi: bitta IP daqiqasiga 30 tadan ko'p AI/bron/sharh/bron-qidirish so'rovi yubora olmaydi (429 xato). Chegara `RATE_LIMIT` o'zgaruvchisi bilan o'zgaradi.
- Admin API'lari `X-Admin-Key` sarlavhasi bilan himoyalangan. Internetdagi serverda `ADMIN_KEY` o'rnatilmagan yoki oson (`admin123` kabi) bo'lsa, admin paneli o'chiq turadi. Token va parollar `.env` da, GitHub'ga yuklanmaydi.

**Saytni tezlashtirish uchun nima qilindi?**
Eng muhimi — N+1 muammosini bartaraf etish: oldin har xona uchun alohida so'rov ketardi, endi hammasi 2 ta so'rovda (`services.rooms_to_dicts`). Bundan tashqari: bazada indekslar (`models.py`), gzip siqish (`main.py`), AI uchun kutish chegarasi (`ai.py`), saytda yuklanish "skeleti" va brauzer keshi (`netlify.toml`).

**Qulaylik uchun nima qilindi?**
Har bo'lim alohida sahifada (qisqa va tushunarli), telefon/planshet/kompyuterga moslashuvchan dizayn (telefonda ochiladigan menyu), klaviatura bilan boshqarish (Tab, Esc, ← →), fokus ramkasi, o'qiladigan kontrast, tushunarli xato xabarlari, sana va narxni avtomatik hisoblash, yuklanish holati, avtomatik to'ldirish (`autocomplete`) maydonlari, harakatni kamaytirish sozlamasini hurmat qilish (`prefers-reduced-motion`).

**Mehmonxona real standartlarga mosmi?**
Bu o'quv (namunaviy) mehmonxona. U Hotelstars Union 4 yulduz mezonlari va O'z DSt 3296:2018 ga *moslab loyihalangan*, lekin rasmiy sertifikatlanmagan. Batafsil, mezonma-mezon jadval: `docs/05-mehmonxona-standartlari.md`.

**Hozircha nimalar yo'q? (halol aytish yaxshi)**
To'lov tizimi, email orqali tasdiqlash (email haqiqiyligi tekshirilmaydi), parolni tiklash ("parolni unutdim"). Mehmon hisob ochmaydi — bronni email va bron kodi bilan boshqaradi. Admin himoyasi oddiy kalit asosida.

## 8. Ish rejasi (4 bosqich)

1. **Poydevor:** baza, API, qoidalar. *(bajarilgan)*
2. **Sayt va AI:** frontend, admin panel, AI ulash, lokal sinov. *(bajarilgan; jonli saytda Groq AI bilan sinalgan)*
3. **Tezlik, qulaylik, testlar, hujjatlar** *(bajarilgan)*
4. **Deploy:** GitHub, Render (backend), Neon (PostgreSQL), Netlify, jonli sinov. Keyin sayqal: kuchliroq admin login, savol-javob mashqi.
