"""
himoya.py — himoya vositalari: admin kaliti tekshiruvi va tezlik cheklovi (rate limit).

Endpointlarda ishlatilishi:
  dependencies=[Depends(require_admin)]            — admin kaliti kerak
  dependencies=[rate_limited("ai", global_limit_name="AI_GLOBAL_LIMIT")]
      — bir IP daqiqada RATE_LIMIT tadan ko'p so'rov yubora olmaydi; hamma IP birgalikda — AI_GLOBAL_LIMIT tadan
Chegaralar qiymati sozlamalar.py da.
"""
import hmac
import threading
import time

from fastapi import Depends, Header, HTTPException, Request

import sozlamalar

BOOKING_LOCK = threading.Lock()      # ikki kishi bir vaqtda oxirgi xonani bron qilib qo'ymasligi uchun
_rate_lock = threading.Lock()
_rate_hits: dict = {}
_admin_fails: list = []              # oxirgi daqiqadagi xato admin urinishlari (IP'dan qat'i nazar, umumiy)


def require_admin(x_admin_key: str = Header(default="")):
    key = sozlamalar.ADMIN_KEY
    if key in sozlamalar.WEAK_ADMIN_KEYS:
        if not sozlamalar.IS_LOCAL:
            raise HTTPException(status_code=503, detail="Admin paneli o'chiq: serverda ADMIN_KEY (kuchli parol) sozlanmagan")
        key = key or "admin123"                      # faqat lokal kompyuterda
    now = time.monotonic()
    with _rate_lock:
        # Parolni taxmin qilib topishdan himoya: xato urinishlar ko'p bo'lsa, qisqa vaqt hamma urinish to'xtatiladi.
        # Umumiy hisoblanadi (IP'ga qaramaydi), chunki X-Forwarded-For sarlavhasini soxtalashtirish mumkin.
        fails = [t for t in _admin_fails if now - t < sozlamalar.RATE_WINDOW]
        _admin_fails[:] = fails
        if len(fails) >= sozlamalar.ADMIN_FAIL_LIMIT:
            retry = int(sozlamalar.RATE_WINDOW - (now - fails[0])) + 1
            raise HTTPException(status_code=429, detail=f"Juda ko'p xato urinish. {retry} soniyadan keyin qayta urinib ko'ring.",
                                headers={"Retry-After": str(retry)})
    # hmac.compare_digest — parolni vaqt bo'yicha taxmin qilib bo'lmaydigan usulda solishtiradi
    if not hmac.compare_digest(x_admin_key.encode("utf-8"), key.encode("utf-8")):
        with _rate_lock:
            _admin_fails.append(now)
        raise HTTPException(status_code=401, detail="Admin kaliti noto'g'ri")


def client_ip(request: Request) -> str:
    """Mehmonning IP manzili. Render proksisi X-Forwarded-For ro'yxatining OXIRIGA o'zi ko'rgan haqiqiy IP'ni qo'shadi.
    Ro'yxat boshini esa foydalanuvchining o'zi yozib yuborishi mumkin (soxta IP), shuning uchun oxirgisi olinadi."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


def _count_hit(key: tuple, limit: int, now: float) -> None:
    """key bo'yicha daqiqadagi so'rovlarni sanaydi; chegaradan oshsa 429. (_rate_lock ichida chaqiriladi.)"""
    hits = [t for t in _rate_hits.get(key, []) if now - t < sozlamalar.RATE_WINDOW]
    if len(hits) >= limit:
        _rate_hits[key] = hits
        retry = int(sozlamalar.RATE_WINDOW - (now - hits[0])) + 1
        raise HTTPException(status_code=429, detail=f"Juda ko'p so'rov. {retry} soniyadan keyin qayta urinib ko'ring.",
                            headers={"Retry-After": str(retry)})
    hits.append(now)
    _rate_hits[key] = hits


def rate_limited(bucket: str, limit_name: str = "RATE_LIMIT", global_limit_name: str = None):
    """
    Dependency: bo'lim (bucket) bo'yicha IP'ning daqiqadagi so'rovlarini sanaydi, oshsa 429 qaytaradi.
    global_limit_name berilsa — bo'limning UMUMIY (barcha IP) chegarasi ham tekshiriladi: sarlavhani soxtalashtirib
    IP almashtirib turgan odam ham bu chegaradan o'ta olmaydi (masalan, bron kodini taxmin qilish).
    """
    def check(request: Request):
        now = time.monotonic()
        with _rate_lock:
            _count_hit((bucket, client_ip(request)), getattr(sozlamalar, limit_name), now)
            if global_limit_name:
                _count_hit((bucket, "*"), getattr(sozlamalar, global_limit_name), now)
            if len(_rate_hits) > 5000:                       # xotira to'lib ketmasligi uchun eskilarini tozalaymiz
                for k in [k for k, v in _rate_hits.items() if not v or now - v[-1] >= sozlamalar.RATE_WINDOW]:
                    del _rate_hits[k]
    return Depends(check)

