"""
suhbat/tahlil.py — savolni tahlil qilish: mavzuga ball berish, shaxsiy ma'lumotni aniqlash, talabga mos xona tavsiyasi.
"""
import re
from typing import List, Tuple

from suhbat.mavzular import INTENTS
from suhbat.tillar import money

# ---------------------------------------------------------------------------
# Asosiy funksiyalar
# ---------------------------------------------------------------------------
def score_intents(q: str) -> List[Tuple[int, str]]:
    """Har mavzu uchun ball: mos kelgan kalit so'zlar uzunliklari yig'indisi."""
    scores = []
    for name, words in INTENTS.items():
        s = sum(len(w) for w in words if re.search(r"(?<!\w)" + re.escape(w), q))
        if s:
            scores.append((s, name))
    return sorted(scores, reverse=True)


def contains_personal_data(text: str) -> bool:
    """Pasport (AB1234567) yoki karta (16 raqam) raqamiga o'xshash matn bormi?"""
    t = text.replace(" ", "").replace("-", "")
    return bool(re.search(r"[A-Za-z]{2}\d{7}", t) or re.search(r"\d{14,19}", t))


def filters_from_text(q: str) -> dict:
    from ai import parse_request_fallback    # kech import: ai.py ham chatbot.py ni ishlatadi (aylana import bo'lmasin)
    return parse_request_fallback(q)


def _fmt(template: str, **kw) -> str:
    try:
        return template.format(**kw)
    except (KeyError, IndexError):
        return template


def _recommendation(q: str, rooms: list, lang: str) -> str:
    from services import rank_rooms
    f = filters_from_text(q)
    useful = f["guests"] or f["max_price"] or f["room_type"] or f["amenities"] or f["audience"]
    if not useful:
        return {"uz": "Sizga mos xonani topish uchun ayting: nechta mehmon, kechasiga qancha (narx), balkon yoki boshqa talab bormi, kim bilan kelasiz (oila, juftlik, do'stlar, ish safari)?",
                "ru": "Чтобы подобрать номер, подскажите: сколько гостей, бюджет за ночь, нужен ли балкон и с кем вы приедете (семья, пара, друзья, командировка)?",
                "en": "To suggest a room, tell me: how many guests, your budget per night, any needs (balcony etc.) and who you're travelling with (family, couple, friends, business)."}[lang]
    ranked = rank_rooms(rooms, f)
    if f["amenities"]:                                       # qulaylik so'ralgan bo'lsa — faqat shu qulaylik bor xonalar
        with_amenity = [r for r in ranked if set(f["amenities"]) & set(r["amenities"])]
        ranked = with_amenity or ranked
    ranked = ranked[:3]
    if not ranked:
        return {"uz": "Afsuski, bunday talabga to'liq mos xona topilmadi. Narx yoki mehmonlar sonini biroz o'zgartirib ko'ring — men qayta tanlab beraman.",
                "ru": "К сожалению, точного совпадения нет. Попробуйте изменить бюджет или число гостей — подберу снова.",
                "en": "Sorry, no room matches all of that. Try adjusting the budget or guest count and I'll search again."}[lang]
    lines = []
    for r in ranked:
        lines.append(f"• {r['name']} — {money(r['price_per_night'])}/{'kecha' if lang == 'uz' else ('ночь' if lang == 'ru' else 'night')}, "
                     f"{r['capacity']} {'kishigacha' if lang == 'uz' else ('гостей' if lang == 'ru' else 'guests max')}, "
                     f"{r['floors']}-{'qavat' if lang == 'uz' else ('этаж' if lang == 'ru' else 'floor')}")
    head = {"uz": "Sizning talabingizga mos xonalar:\n", "ru": "Подходящие номера:\n", "en": "Rooms that fit your request:\n"}[lang]
    tail = {"uz": "\nBo'sh xonalarni aniq ko'rish uchun «Xonalar» bo'limida sanani tanlang yoki yuqoridagi «AI qidiruv» ga shu gapni yozing.",
            "ru": "\nЧтобы увидеть свободные номера, выберите даты в разделе «Xonalar».",
            "en": "\nPick your dates in the Rooms section to see what's available."}[lang]
    return head + "\n".join(lines) + tail


