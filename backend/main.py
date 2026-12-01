"""
main.py — backendning kirish nuqtasi (FastAPI). Bu fayl KICHIK: faqat ilovani yig'adi.

Ishga tushirish:  uvicorn main:app --reload        (yoki PyCharm'da shu faylni Run qiling)
Avtomatik hujjat (Swagger): http://127.0.0.1:8000/docs

QAYERDA NIMA (batafsil: BU_YERDA_NIMA.md):
  routerlar/mehmonxona.py  — mehmonxona profili, xonalar, bron qilish, sharhlar
  routerlar/yordamchi_ai.py — AI chat va AI qidiruv
  routerlar/admin.py       — admin paneli
  services.py              — biznes qoidalar (band-bo'shlik, narx, AI saralash)
  ai.py, chatbot.py        — sun'iy intellekt (Hugging Face + zaxira qoidalar)
  hotel_info.py            — mehmonxona haqidagi barcha ma'lumot (bino, qavatlar, hujjatlar, qoidalar)
  sozlamalar.py, himoya.py — sozlamalar va himoya (admin kaliti, tezlik cheklovi)
"""
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

import ai
import baza_tayyorlash
from routerlar import admin, mehmonxona, yordamchi_ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Server yoqilganda bir marta ishlaydi: bazani tayyorlaydi (baza_tayyorlash.py)."""
    baza_tayyorlash.tayyorla()
    yield


app = FastAPI(title="Silk Road Grand Hotel — bron tizimi (AI yordamchi bilan)", lifespan=lifespan)

# Javobni siqish (gzip): katta javoblar kichrayadi => sayt tezroq ochiladi
app.add_middleware(GZipMiddleware, minimum_size=500)

# CORS: Netlify'dagi sayt (boshqa domen) backendga murojaat qila olishi uchun
origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])


@app.middleware("http")
async def add_process_time(request, call_next):
    """Har bir javobga "X-Process-Time" (millisekund) sarlavhasini qo'shadi — tezlikni o'lchash uchun."""
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.perf_counter() - start) * 1000:.1f}ms"
    # Xavfsizlik sarlavhalari (sayt uchun ham netlify.toml da xuddi shunday bor)
    response.headers.update(XAVFSIZLIK_SARLAVHALARI)
    return response


XAVFSIZLIK_SARLAVHALARI = {
    "X-Content-Type-Options": "nosniff",                  # brauzer javob turini "taxmin qilmaydi"
    "X-Frame-Options": "DENY",                            # API'ni begona sahifa ichiga (iframe) qo'yib bo'lmaydi
    "Referrer-Policy": "no-referrer",
    "Strict-Transport-Security": "max-age=31536000",      # faqat https (lokalda brauzer buni e'tiborsiz qoldiradi)
}


@app.get("/api/health")
def health():
    return {"status": "ok", "ai_enabled": ai.ai_enabled(), "model": ai.active_model()}


for modul in (mehmonxona, yordamchi_ai, admin):
    app.include_router(modul.router)
