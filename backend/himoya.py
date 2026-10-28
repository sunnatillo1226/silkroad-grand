"""
himoya.py — himoya vositalari: admin kaliti tekshiruvi va tezlik cheklovi (rate limit).

Endpointlarda ishlatilishi:
  dependencies=[Depends(require_admin)]            — admin kaliti kerak
  dependencies=[rate_limited("ai")]                — bir IP daqiqada RATE_LIMIT tadan ko'p so'rov yubora olmaydi
  dependencies=[rate_limited("auth", "AUTH_LIMIT")] — kirish/ro'yxatdan o'tish uchun qattiqroq chegara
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


def require_admin(x_admin_key: str = Header(default="")):
    key = sozlamalar.ADMIN_KEY
    if key in sozlamalar.WEAK_ADMIN_KEYS:
        if not sozlamalar.IS_LOCAL:
            raise HTTPException(status_code=503, detail="Admin paneli o'chiq: serverda ADMIN_KEY (kuchli parol) sozlanmagan")
        key = key or "admin123"                      # faqat lokal kompyuterda
    # hmac.compare_digest — parolni vaqt bo'yicha taxmin qilib bo'lmaydigan usulda solishtiradi
    if not hmac.compare_digest(x_admin_key.encode("utf-8"), key.encode("utf-8")):
        raise HTTPException(status_code=401, detail="Admin kaliti noto'g'ri")


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")        # Render/Netlify proksi orqasida haqiqiy IP shu yerda
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limited(bucket: str, limit_name: str = "RATE_LIMIT"):
    """Dependency: bo'lim (bucket) bo'yicha IP'ning daqiqadagi so'rovlarini sanaydi, oshsa 429 qaytaradi."""
    def check(request: Request):
        now = time.monotonic()
        key = (bucket, client_ip(request))
        with _rate_lock:
            hits = [t for t in _rate_hits.get(key, []) if now - t < sozlamalar.RATE_WINDOW]
            if len(hits) >= getattr(sozlamalar, limit_name):
                _rate_hits[key] = hits
                retry = int(sozlamalar.RATE_WINDOW - (now - hits[0])) + 1
                raise HTTPException(status_code=429, detail=f"Juda ko'p so'rov. {retry} soniyadan keyin qayta urinib ko'ring.",
                                    headers={"Retry-After": str(retry)})
            hits.append(now)
            _rate_hits[key] = hits
            if len(_rate_hits) > 5000:                       # xotira to'lib ketmasligi uchun eskilarini tozalaymiz
                for k in [k for k, v in _rate_hits.items() if not v or now - v[-1] >= sozlamalar.RATE_WINDOW]:
                    del _rate_hits[k]
    return Depends(check)

