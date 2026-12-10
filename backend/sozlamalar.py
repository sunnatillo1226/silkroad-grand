"""
sozlamalar.py — loyihaning barcha sozlamalari va chegaralari BIR joyda.

Qiymatlar .env fayldan (yoki Render -> Environment dan) o'qiladi; .env.example da namuna bor.
Boshqa fayllar bu yerdan `sozlamalar.NOM` ko'rinishida foydalanadi (o'zgarsa, hamma joyda yangilanadi).
"""
import os
from datetime import date, datetime, timedelta, timezone

from database import engine          # database.py .env ni ham shu yerda yuklaydi
import hotel_info                    # mehmonxona qoidalari (bron cheklovi shu yerda e'lon qilingan)

# ---- Admin paneli
ADMIN_KEY = os.getenv("ADMIN_KEY", "")
# Lokal kompyuterda (SQLite) ADMIN_KEY bo'sh bo'lsa, qulaylik uchun "admin123" ishlaydi.
# Internetdagi serverda (PostgreSQL) esa oson topiladigan yoki bo'sh parol bilan admin paneli O'CHIQ turadi.
WEAK_ADMIN_KEYS = {"", "admin123", "admin", "password", "changeme"}
IS_LOCAL = engine.dialect.name == "sqlite"

# ---- Mehmonxona vaqti: Toshkent (UTC+5, O'zbekistonda yozgi vaqt yo'q)
# Render serveri UTC da ishlaydi. date.today() ishlatilsa, Toshkentda 00:00–05:00 orasida server hali "kecha" deb o'ylardi:
# "bugun keladiganlar" ro'yxati, o'tgan sanaga bron va bekor qilish qoidalari 5 soat kechikardi.
TOSHKENT = timezone(timedelta(hours=5), "Asia/Tashkent")


def bugun() -> date:
    """Mehmonxona (Toshkent) bo'yicha bugungi sana. Barcha sana qoidalari shu funksiyadan foydalanadi."""
    return datetime.now(TOSHKENT).date()


# ---- Bron qoidalari (real mehmonxona qoidalari)
MAX_NIGHTS = 30            # bir bronda eng ko'pi bilan 30 kecha
MAX_DAYS_AHEAD = 365       # bronni eng ko'pi bilan 1 yil oldin qilish mumkin
# Bitta mehmon (bir xil email YOKI hujjat raqami) uchun cheklov (.env: MAX_XONA_BIR_SANAGA, MAX_FAOL_BRON).
# Ko'proq kerak bo'lsa — guruh broni resepshn orqali. Qiymatlar hotel_info.BOOKING_LIMITS da (sayt va AI ham shuni ko'radi).
MAX_ROOMS_SAME_DATES = hotel_info.BOOKING_LIMITS["same_dates"]     # bir kechaga eng ko'pi bilan nechta xona
MAX_ACTIVE_BOOKINGS = hotel_info.BOOKING_LIMITS["active"]          # jami nechta faol (hali tugamagan) bron
CALENDAR_MAX_DAYS = 120    # bandlik kalendari eng ko'pi bilan necha kunni ko'rsatadi

# ---- Sayt manzili: bron QR-kodi shu manzildagi admin panelga olib boradi (Netlify manzili o'zgarsa, .env da SITE_URL)
SITE_URL = os.getenv("SITE_URL", "https://amor-grand-hotel.netlify.app").rstrip("/")

# ---- Tezlik cheklovi (himoya.py shundan foydalanadi)
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "30"))     # daqiqasiga so'rovlar soni (har bir bo'lim uchun alohida)
RATE_WINDOW = 60                                    # soniya
# Bron kodini taxmin qilishdan himoya: "Mening bronlarim" so'rovlarining UMUMIY (barcha IP) chegarasi, daqiqasiga.
LOOKUP_GLOBAL_LIMIT = int(os.getenv("LOOKUP_GLOBAL_LIMIT", "150"))
# Boshqa bo'limlarning umumiy (barcha IP birgalikda) chegarasi, daqiqasiga: spam va AI kvotasini sarflashdan himoya.
AI_GLOBAL_LIMIT = int(os.getenv("AI_GLOBAL_LIMIT", "120"))
BOOKING_GLOBAL_LIMIT = int(os.getenv("BOOKING_GLOBAL_LIMIT", "40"))
REVIEW_GLOBAL_LIMIT = int(os.getenv("REVIEW_GLOBAL_LIMIT", "30"))
# Admin kalitini taxmin qilishdan himoya: daqiqada shuncha xato urinishdan keyin admin qisqa vaqt qulflanadi.
ADMIN_FAIL_LIMIT = int(os.getenv("ADMIN_FAIL_LIMIT", "10"))
