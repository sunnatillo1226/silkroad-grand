"""
routerlar/yordamchi_ai.py — sun'iy intellekt: mehmonxona chati va AI qidiruv.

  POST /api/ai/chat, /api/ai/recommend
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import ai
import chatbot
import schemas
from database import get_db
from himoya import rate_limited
from services import rank_rooms, rooms_to_dicts
from umumiy import all_rooms, check_dates

router = APIRouter()


@router.post("/api/ai/chat", dependencies=[rate_limited("ai", global_limit_name="AI_GLOBAL_LIMIT")])
def ai_chat(data: schemas.ChatRequest, db: Session = Depends(get_db)):
    """Mehmonxona yordamchisi. Xonalar ma'lumotini bazadan olib, AI'ga beradi."""
    rooms = rooms_to_dicts(db, all_rooms(db).all())
    messages = [m.model_dump() for m in data.messages]
    answer, source, suggestions = ai.chat_answer(messages, rooms)
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    return {"answer": answer, "source": source, "suggestions": suggestions,
            "images": chatbot.photo_images(last_user, rooms),         # rasm savoli bo'lsa — suratlar (chatda ko'rsatiladi)
            "location": chatbot.location_card(last_user)}             # manzil savoli bo'lsa — xarita va yo'l ko'rsatish


@router.post("/api/ai/recommend", dependencies=[rate_limited("ai", global_limit_name="AI_GLOBAL_LIMIT")])
def ai_recommend(data: schemas.RecommendRequest, db: Session = Depends(get_db)):
    """
    "2 kishi, balkonli, 100$ gacha" kabi erkin matnni tushunib, mos xonalarni topadi.
    Jarayon: matn -> AI filtrlarga ajratadi -> bazadan xonalar -> ball bo'yicha saralash.
    """
    if data.check_in and data.check_out:
        check_dates(data.check_in, data.check_out)       # xona qidiruvi va bron bilan bir xil sana qoidalari
    filters = ai.parse_request(data.text)
    rooms = rooms_to_dicts(db, all_rooms(db).all(), data.check_in, data.check_out)
    if data.check_in and data.check_out:
        rooms = [r for r in rooms if r["available"]]   # faqat bo'sh xonalar
    return {"filters": filters, "rooms": rank_rooms(rooms, filters)[:4]}
