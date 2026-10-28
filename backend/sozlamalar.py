"""
sozlamalar.py — loyihaning barcha sozlamalari va chegaralari BIR joyda.

Qiymatlar .env fayldan (yoki Render -> Environment dan) o'qiladi; .env.example da namuna bor.
Boshqa fayllar bu yerdan `sozlamalar.NOM` ko'rinishida foydalanadi (o'zgarsa, hamma joyda yangilanadi).
"""
import os

from database import engine          # database.py .env ni ham shu yerda yuklaydi

# ---- Admin paneli
ADMIN_KEY = os.getenv("ADMIN_KEY", "")
# Lokal kompyuterda (SQLite) ADMIN_KEY bo'sh bo'lsa, qulaylik uchun "admin123" ishlaydi.
# Internetdagi serverda (PostgreSQL) esa oson topiladigan yoki bo'sh parol bilan admin paneli O'CHIQ turadi.
WEAK_ADMIN_KEYS = {"", "admin123", "admin", "password", "changeme"}
IS_LOCAL = engine.dialect.name == "sqlite"

# ---- Bron qoidalari (real mehmonxona qoidalari)
MAX_NIGHTS = 30            # bir bronda eng ko'pi bilan 30 kecha
MAX_DAYS_AHEAD = 365       # bronni eng ko'pi bilan 1 yil oldin qilish mumkin

# ---- Tezlik cheklovi (himoya.py shundan foydalanadi)
RATE_LIMIT = int(os.getenv("RATE_LIMIT", "30"))     # daqiqasiga so'rovlar soni (har bir bo'lim uchun alohida)
RATE_WINDOW = 60                                    # soniya
