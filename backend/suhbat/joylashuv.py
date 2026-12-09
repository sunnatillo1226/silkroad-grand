"""
suhbat/joylashuv.py — chatda manzil so'ralsa, javobga xarita va "yo'l ko'rsatish" havolalari qo'shiladi.

location_card(savol) -> dict | None
  {"name", "address", "lat", "lon", "embed" (OpenStreetMap xarita), "links": [{"title", "url"}], "note"}
Koordinatalar hotel_info.HOTEL dan olinadi (sayt "Manzil" sahifasi bilan bir xil nuqta).
"""
from typing import List, Optional

from hotel_info import HOTEL
from suhbat.matn import has_word, normalize
from suhbat.mavzular import INTENTS
from suhbat.tahlil import score_intents

# Xarita/yo'l so'ralganini aniq bildiruvchi so'zlar (shular bo'lsa, boshqa mavzu bo'lsa ham xarita chiqadi)
MAP_WORDS = ["xarita", "lokatsiya", "geolokatsiya", "joylashuv", "manzil", "adres", "yo'l ko'rsat", "qanday boraman", "qanday borsam",
             "qanday yetib", "qanday kelaman", "navigatsiya", "location", "map", "directions", "address", "how to get",
             "карт", "адрес", "маршрут", "как доехать", "как добраться", "как пройти", "локац", "где находится"]
# Faqat "qayerda?" — umumiy so'z: "fitnes zal qayerda?" bo'lsa, xarita emas, zal haqida javob kerak
GENERIC_LOCATION = ["qayerda", "qayerga", "where is", "где вы", "yo'l"]


def is_location_question(question: str) -> bool:
    q = normalize(question)
    if has_word(q, MAP_WORDS):
        return True
    scores = score_intents(q)
    other = [n for _, n in scores if n not in ("location", "airport", "greeting", "thanks")]
    return bool(scores) and scores[0][1] in ("location", "airport") and not other


def only_generic_location(q: str) -> bool:
    """Savoldagi joylashuv so'zlari faqat umumiy ("qayerda") — boshqa mavzu bo'lsa, o'shanga javob beriladi."""
    strong = [w for w in INTENTS["location"] if w not in GENERIC_LOCATION]
    return not has_word(q, strong) and not has_word(q, MAP_WORDS)


def location_card(question: str) -> Optional[dict]:
    if not is_location_question(question):
        return None
    lat, lon, d = HOTEL["latitude"], HOTEL["longitude"], 0.006
    links: List[dict] = [
        {"title": "Google Maps", "url": f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"},
        {"title": "Yandex Xaritalar", "url": f"https://yandex.uz/maps/?pt={lon},{lat}&z=17&l=map"},
        {"title": "Yo'l ko'rsatish", "url": f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}"},
    ]
    return {
        "name": HOTEL["name"], "address": HOTEL["address"], "lat": lat, "lon": lon,
        "embed": (f"https://www.openstreetmap.org/export/embed.html?bbox={lon - d * 1.6},{lat - d},{lon + d * 1.6},{lat + d}"
                  f"&layer=mapnik&marker={lat},{lon}"),
        "links": links,
        "note": "Namunaviy manzil (o'quv loyihasi). \"Yo'l ko'rsatish\" turgan joyingizdan yo'nalish chizadi.",
    }
