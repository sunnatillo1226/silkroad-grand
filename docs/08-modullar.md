# 8. Loyiha tarkibi: modul fayllari, interfeys va qo'shimcha obyektlar

Dastur bitta katta fayl emas. U vazifasi bo'yicha ajratilgan qismlardan iborat:

| Qism | Nima | Bizda |
|---|---|---|
| **Loyiha (asosiy) fayli** | Butun dasturni ishga tushiradi | `main.py` (ildizda), `backend/main.py` |
| **Modul fayllari** | Dasturning mantiqi. Har modul bitta ishni bajaradi | Backend'da 27 ta `.py`, frontend'da 16 ta `.js` |
| **Interfeys** | Foydalanuvchi ko'radigan qism va modullar bir-biri bilan gaplashadigan "eshiklar" | 11 ta HTML sahifa + `style.css`; 23 ta API manzili; `chatbot.py`, `aloqa.js` kabi interfeys fayllari |
| **Qo'shimcha obyektlar** | Kod emas, lekin dastur ishlashi uchun kerak | 65 ta rasm, sozlama fayllari, baza, testlar, hujjatlar |

---

## 1. Loyiha (asosiy) fayli

| Fayl | Vazifasi |
|---|---|
| `main.py` (loyiha ildizida) | PyCharm'da Run bosilganda backend (8000-port) va saytni (5500-port) birga yoqadi, brauzerni ochadi |
| `backend/main.py` | Server ilovasini yig'adi: modullarni (routerlarni) ulaydi, gzip, CORS, `/api/health` |

---

## 2. Modul fayllari

### 2.1. Backend (Python, FastAPI) — `backend/`

| Modul | Vazifasi | Qaysi modullarni ishlatadi |
|---|---|---|
| `routerlar/mehmonxona.py` | Xonalar, bron qilish/ko'rish/o'zgartirish/bekor qilish, sharhlar | `schemas`, `services`, `models`, `ai`, `himoya`, `umumiy` |
| `routerlar/yordamchi_ai.py` | AI chat va AI qidiruv | `ai`, `chatbot`, `services` |
| `routerlar/admin.py` | Admin paneli: statistika, resepshn, mehmonlar bazasi va xodim izohlari | `himoya`, `models`, `schemas` |
| `services.py` | Biznes qoidalar: xona bandligi (`peak_occupancy`), narx, xonalarni ball bilan saralash | `models` |
| `models.py` | Baza jadvallari: `Room`, `Booking`, `Review`, `GuestNote` | `database` |
| `schemas.py` | Kiruvchi/chiquvchi ma'lumotni tekshirish (Pydantic) | — |
| `database.py` | Bazaga ulanish (lokal: SQLite, bulut: PostgreSQL/Neon) | — |
| `ai.py` | Sun'iy intellekt: Groq (`gpt-oss-120b`, limitda `gpt-oss-20b`), matndan filtr ajratish, sharh kayfiyati | `chatbot` (zaxira), `hotel_info` |
| `chatbot.py` | **Suhbat modulining interfeysi** (2.3-bo'limga qarang) | `suhbat/` |
| `suhbat/matn.py` | Matnni normallashtirish, so'z qidirish, tilni aniqlash | — |
| `suhbat/tillar.py` | Ko'p tillilik, "rus tilida javob ber" buyrug'i | `matn` |
| `suhbat/xonalar.py` | Savoldan xona nomini topish, xona haqida javob | `matn`, `tillar` |
| `suhbat/mavzular.py` | Ma'lumot: mavzular kalit so'zlari, tayyor javoblar, takliflar | `tillar` |
| `suhbat/tahlil.py` | Mavzuga ball berish, shaxsiy ma'lumotni aniqlash, xona tavsiya qilish | `mavzular`, `tillar` |
| `suhbat/rasmlar.py` | Rasm so'ralgan savollar | `matn`, `mavzular`, `xonalar` |
| `suhbat/joylashuv.py` | Manzil so'ralsa: chatga xarita va "Yo'l ko'rsatish" havolalari | `matn`, `mavzular`, `tahlil` |
| `suhbat/javob.py` | Yakuniy javobni tanlash (asosiy mantiq) | yuqoridagi hammasi |
| `hotel_info.py` | Mehmonxona haqidagi barcha ma'lumot: bino, qavatlar, hujjatlar, qoidalar | — |
| `himoya.py` | Admin kaliti, tezlik cheklovi, qo'sh bronga qarshi qulf | `sozlamalar` |
| `sozlamalar.py` | Barcha sozlamalar bir joyda (`.env` dan o'qiladi) | — |
| `umumiy.py` | Bron kodi (`SR-2026-00001`), bronni email + kod bilan topish | `models` |
| `seed.py`, `baza_tayyorlash.py` | Boshlang'ich ma'lumot (8 xona turi, 84 xona) va server yonganda bazani tayyorlash | `models`, `database` |

### 2.2. Frontend (JavaScript) — `frontend/js/`

| Modul | Vazifasi |
|---|---|
| `umumiy/yordamchi.js` | Hamma sahifa uchun yordamchilar: `$`, `esc` (XSS himoyasi), belgilar, sana funksiyalari |
| `umumiy/aloqa.js` | **Server bilan aloqa interfeysi**: `api()`, `mehmonxona()`, `xonalarRoyxati()` |
| `umumiy/sahifa.js` | Menyu, "tepaga" tugmasi, pastki qism, AI holati |
| `umumiy/chat.js` | AI chat oynasi (tashqariga `chat.och()`, `chat.yubor()` beradi) |
| `umumiy/xlsx.js` | Excel (.xlsx) fayl yasaydi (tashqi kutubxonasiz); faqat admin panelda ishlatiladi (mehmonlar bazasini yuklab olish) |
| `xona.js` | Xona kartasi va xona oynasi: suratlar, bron formasi, sharhlar |
| `bosh.js`, `xonalar.js`, `bino.js`, `kutib-olish.js`, `qulayliklar.js`, `suratlar.js`, `manzil.js`, `qoidalar.js`, `bronlarim.js`, `admin.js` | Har sahifaning o'z moduli (nomi sahifa nomi bilan bir xil) |

Ulanish tartibi muhim, chunki har bir fayl o'zidan oldingilarini ishlatadi:
`config.js → yordamchi.js → aloqa.js → sahifa.js → chat.js → xona.js → <sahifa>.js`

### 2.3. Modul + interfeys: suhbat moduli misolida

Suhbat mexanizmi `suhbat/` papkasidagi 8 ta moduliga bo'lingan. Boshqa fayllar (`ai.py`, `routerlar/yordamchi_ai.py`, testlar) bu papkaga to'g'ridan-to'g'ri murojaat qilmaydi: ular faqat **interfeys fayli** `chatbot.py` dan foydalanadi. Interfeys tashqariga faqat kerakli narsalarni ochadi:

```python
# chatbot.py — suhbat modulining INTERFEYSI
from suhbat.javob import reply, suggestions_for      # savolga javob va keyingi savol takliflari
from suhbat.matn import has_word
from suhbat.rasmlar import photo_images              # chat javobiga suratlar
from suhbat.tahlil import contains_personal_data     # pasport/karta raqami yozilganmi
from suhbat.tillar import EXTRA_LANGS, LANG_NAMES, lang_command
```

Foydasi: `suhbat/` ichidagi tuzilish o'zgarsa ham, uni ishlatadigan fayllarni o'zgartirish shart bo'lmaydi.

---

## 3. Interfeys

### 3.1. Foydalanuvchi interfeysi (UI) — `frontend/`

| Fayl | Sahifa |
|---|---|
| `index.html` | Bosh sahifa: qidiruv, AI qidiruv, mashhur xonalar |
| `xonalar.html` | Xonalar: filtrlar, "Kimlar uchun?", saralash |
| `bino.html` | Bino: qavatlar, kirish, balkondan ko'rinish |
| `kutib-olish.html` | Kutib olish: 5 bosqich, valet, xodimlar |
| `qulayliklar.html` | Qulayliklar va xizmatlar |
| `suratlar.html` | Suratlar galereyasi |
| `manzil.html` | Xarita, aloqa, masofalar |
| `qoidalar.html` | Bron uchun hujjatlar va shartlar |
| `bronlarim.html` | Bronni ko'rish, o'zgartirish, bekor qilish |
| `admin.html` | Admin panel |
| `404.html` | "Sahifa topilmadi" |
| `style.css` | Butun saytning ko'rinishi (telefon, planshet, kompyuter) |

### 3.2. Dasturiy interfeys (API) — sayt va server orasida

Sayt server bilan JSON orqali, quyidagi manzillar bo'yicha gaplashadi (to'liq hujjat: `https://silkroad-grand.onrender.com/docs`):

| Usul | Manzil | Vazifasi |
|---|---|---|
| GET | `/api/health` | Server holati, AI yoqilganmi |
| GET | `/api/hotel` | Mehmonxona ma'lumoti |
| GET | `/api/rooms` | Xonalar (sana, mehmonlar soni, tur bo'yicha) |
| GET | `/api/rooms/{id}` | Bitta xona |
| GET | `/api/rooms/{id}/calendar` | Xona bandlik kalendari |
| GET | `/api/rooms/{id}/reviews` | Xona sharhlari |
| POST | `/api/bookings` | Bron qilish |
| GET | `/api/bookings` | Bronni email + kod bilan topish |
| PATCH | `/api/bookings/{id}` | Bronni o'zgartirish: xona, sanalar, mehmonlar; ism, email, telefon (aloqa ma'lumotlarini bron boshlangandan keyin ham tuzatsa bo'ladi) |
| POST | `/api/bookings/recover` | Bron kodi yo'qolsa: email + hujjat raqami bilan faol bronlar |
| POST | `/api/bookings/{id}/cancel` | Bronni bekor qilish |
| POST | `/api/reviews` | Sharh qoldirish |
| POST | `/api/ai/chat` | AI chat |
| POST | `/api/ai/recommend` | AI qidiruv |
| GET | `/api/admin/stats`, `/api/admin/bookings` | Admin statistikasi (kalit bilan) |
| GET | `/api/admin/guests?q=` | Mehmonlar bazasi: email bo'yicha yig'ilgan mehmonlar, bronlar tarixi, izoh (kalit bilan) |
| PUT | `/api/admin/guests/note` | Mehmon haqida xodim izohini saqlash (kalit bilan) |

### 3.3. Tashqi interfeys — AI xizmati

`ai.py` Groq'ga OpenAI formatidagi so'rov yuboradi (`/openai/v1/chat/completions`). Qaysi xizmat ishlatilishini `chat_provider()` funksiyasi hal qiladi: `GROQ_API_KEY` bo'lsa Groq, bo'lmasa `HF_TOKEN` bo'lsa Hugging Face, ikkalasi ham bo'lmasa zaxira rejim.

---

## 4. Qo'shimcha obyektlar

| Obyekt | Nima | Qayerda |
|---|---|---|
| Rasmlar | 65 ta surat: bino, lobbi, xonalar, hammom, balkon, restoran, zallar, hovli, xiyobon, avtoturargoh | `frontend/img/` (mualliflar: `img/MUALLIFLAR.md`) |
| Baza | 4 jadval: `rooms`, `bookings`, `reviews`, `guest_notes` | Lokal: `backend/hotel.db` (SQLite); internetda: Neon (PostgreSQL) |
| Sozlamalar | Backend manzili; Netlify va Render sozlamalari; kalitlar namunasi | `frontend/config.js`, `frontend/netlify.toml`, `backend/Procfile`, `backend/.env.example` |
| Kutubxonalar ro'yxati | Python paketlari | `backend/requirements.txt`, `requirements-dev.txt` |
| Qidiruv tizimlari uchun | Google'ga sahifalar ro'yxati | `frontend/robots.txt`, `frontend/sitemap.xml` |
| Testlar | 126 ta backend testi; brauzerda 189 tekshiruv | `backend/tests/`, `frontend/tests/sayt_testi.js` |
| Avtomatik tekshiruv | GitHub'ga har yuklashda testlar o'zi yuradi | `.github/workflows/test.yml` |
| Hujjatlar | Talablar, loyihalash, test, tezlik, standartlar, fayllar xaritasi | `docs/`, `README.md`, `backend/BU_YERDA_NIMA.md` |

---

## 5. Modullar bir-biriga qanday bog'langan

```mermaid
flowchart LR
  subgraph UI["Interfeys (sayt)"]
    HTML["11 ta HTML + style.css"]
  end
  subgraph FE["Frontend modullari"]
    Y["yordamchi.js"] --> A["aloqa.js (api)"]
    A --> S["sahifa.js"]
    A --> C["chat.js"]
    A --> P["xona.js, <sahifa>.js"]
  end
  subgraph BE["Backend modullari"]
    R["routerlar/ (API)"] --> SV["services.py"]
    R --> SC["schemas.py"]
    SV --> M["models.py"] --> D["database.py"]
    R --> AI["ai.py"]
    AI --> CB["chatbot.py (interfeys)"] --> SU["suhbat/ (8 modul)"]
  end
  HTML --> FE
  A -- "JSON (REST API)" --> R
  AI -- "HTTPS" --> G["Groq (AI xizmati)"]
  D --> DB[("Neon PostgreSQL")]
```

---

## 6. Nega modullarga ajratildi

- **Topish oson:** "xato chatda" bo'lsa, `suhbat/` yoki `chat.js` ga qaraladi, butun loyihani o'qish shart emas.
- **O'zgartirish xavfsiz:** modul ichidagi o'zgarish interfeysdan tashqariga chiqmaydi.
- **Sinash oson:** har modul alohida testlanadi (`tests/test_api.py`).
- **Kengaytirish oson:** yangi AI xizmati qo'shish uchun faqat `ai.py` dagi `chat_provider()` o'zgaradi.

**23-noyabr 2026 dagi o'zgarishlar:** `chatbot.py` (812 qator) `suhbat/` paketidagi 7 modulga (keyin manzil uchun 8-modul `joylashuv.py` qo'shildi) va interfeys fayliga bo'lindi; frontend'dagi `umumiy.js` (294 qator) 4 modulga bo'lindi. Bo'lishdan oldin va keyin dastur bir xil ishlashi testlar bilan tekshirildi: backend testlari, 20 ta savolga javoblarni solishtirish, brauzerda 137 ta tekshiruv.
