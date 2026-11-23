# 7. Kengaytirish qo'llanmasi — loyihani kelajakda qanday o'zgartiramiz?

Har bir yangi narsa uchun **bitta aniq joy** bor. Eng ko'p kerak bo'ladigan ishlar:

## 1. Xona narxi, nomi yoki tavsifini o'zgartirish
`backend/seed.py` dagi `ROOMS` ro'yxati. Nom, tavsif, suratlar mavjud bazaga ham avtomatik ko'chadi (`sync_room_display`); **narx va xonalar soni esa faqat bo'sh bazaga yoziladi** — ishlayotgan bazada ularni SQL yoki admin orqali o'zgartiring (kodda emas).

## 2. Mehmonxona haqidagi matn (qoidalar, hujjatlar, qavatlar)
`backend/hotel_info.py` — sayt ham, AI ham shu yerdan oladi, shuning uchun bir joyda o'zgartirsangiz yetadi.

## 3. Yangi API manzil
1. `backend/routerlar/mehmonxona.py` (yoki yangi fayl, ichida `router = APIRouter()`) ga `@router.get("/api/...")` funksiya yozing.
2. Yangi fayl bo'lsa — `backend/main.py` oxiridagi `for modul in (...)` ro'yxatiga qo'shing.
3. `tests/test_api.py` ga test yozing, `python -m pytest -q` bilan tekshiring.
Cheklov: `dependencies=[rate_limited("nom")]`; faqat admin uchun `dependencies=[Depends(require_admin)]` (`himoya.py`).

## 4. Bazaga yangi ustun yoki jadval
`backend/models.py` ga qo'shing. Yangi jadval o'zi yaratiladi. Mavjud jadvalga yangi ustun bo'lsa — `baza_tayyorlash.py` ga `ALTER TABLE ... ADD COLUMN` qatorini qo'shing.

## 5. Bron qoidalari
`backend/sozlamalar.py`: eng ko'pi bilan necha kecha (`MAX_NIGHTS`), necha kun oldin (`MAX_DAYS_AHEAD`), so'rovlar chegarasi.

## 6. Internetga chiqarish ro'yxati (har safar)
- [ ] `cd backend && python -m pytest -q` — hammasi o'tdimi (GitHub'da ham avtomatik: `.github/workflows/test.yml`)
- [ ] Render → Environment: `ADMIN_KEY`, `DATABASE_URL`, `GROQ_API_KEY` (ixtiyoriy), `ALLOWED_ORIGINS`
- [ ] `frontend/config.js` dagi `API_URL` va `frontend/netlify.toml` dagi Render manzili bir xilmi
- [ ] Netlify'da saytni oching, Ctrl+F5

## Kelajak uchun g'oyalar (hali qilinmagan)
| G'oya | Qayerga |
|---|---|
| To'lov tizimi | alohida router + `Booking` ga `paid` maydoni |
| Bron tasdig'i emailga | `routerlar/mehmonxona.py` → `create_booking` oxiriga email xizmati |
| Admin uchun login (kalit o'rniga) | `himoya.py` |
| Bazani versiyalash (Alembic) | `baza_tayyorlash.py` o'rniga |
