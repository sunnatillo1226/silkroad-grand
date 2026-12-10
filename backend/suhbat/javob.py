"""
suhbat/javob.py — asosiy mantiq: savolga yakuniy javobni tanlaydi (barcha boshqa modullardan foydalanadi).
"""
from typing import List, Optional, Tuple

import hotel_info
from hotel_info import HOTEL
from suhbat.matn import has_word, normalize
from suhbat.mavzular import ANSWERS, FOLLOW_UPS, LANG_NOTE, NON_HOTEL_WORDS, OFF_TOPIC_NOTE
from suhbat.rasmlar import photo_reply
from suhbat.tahlil import _fmt, _recommendation, contains_personal_data, filters_from_text, score_intents
from suhbat.tillar import EXTRA_LANGS, LANG_SWITCHED, lang_command, money, session_lang
from suhbat.xonalar import find_room, room_attribute, room_summary

def reply(question: str, history: Optional[List[dict]], rooms: list, force_lang: Optional[str] = None) -> Tuple[str, List[str]]:
    """
    Savolga javob va keyingi savol takliflarini qaytaradi.
    history — oldingi xabarlar (oxirgisi — hozirgi savol bo'lishi mumkin); kontekst uchun ishlatiladi.
    force_lang — javob tilini majburan belgilaydi (til almashtirish buyrug'idan keyin).
    """
    history = history or []

    # "Rus tilida javob ber": oldingi savolga shu tilda javob beramiz (oldingi savol bo'lmasa — tasdiqlash xabari)
    cmd = None if force_lang else lang_command(question)
    if cmd:
        prev = next((m.get("content", "") for m in reversed(history)
                     if m.get("role") == "user" and m.get("content") != question and not lang_command(m.get("content", ""))), None)
        if prev:
            return reply(prev, history, rooms, force_lang=cmd)
        body = EXTRA_LANGS[cmd]["body"] if cmd in EXTRA_LANGS else cmd
        text = EXTRA_LANGS[cmd]["intro"] if cmd in EXTRA_LANGS else LANG_SWITCHED[cmd]
        return text, FOLLOW_UPS.get(body, FOLLOW_UPS["uz"]).get("default", FOLLOW_UPS["uz"]["default"])

    target = force_lang or session_lang(history, question)
    if target in EXTRA_LANGS:
        info = EXTRA_LANGS[target]
        text, sug = _answer(question, history, rooms, info["body"])
        explained = any(m.get("role") == "assistant" and m.get("content", "").startswith(info["intro"]) and info["label"] in m.get("content", "") for m in history[-6:])
        if explained:                                     # izoh allaqachon berilgan: har javobda takrorlamaymiz
            return text, sug
        return f"{info['intro']} {info['label']}\n\n{text}", sug
    return _answer(question, history, rooms, target)


def _answer(question: str, history: List[dict], rooms: list, lang: str) -> Tuple[str, List[str]]:
    """Tayyor javob (lang: faqat 'uz', 'ru' yoki 'en')."""
    q = normalize(question).strip()
    sug = FOLLOW_UPS.get(lang, FOLLOW_UPS["uz"])

    if contains_personal_data(question):
        warn = {"uz": "Xavfsizlik uchun pasport yoki karta raqamini chatga yozmang. Hujjat raqami faqat bron formasida kiritiladi va faqat oxirgi 3 raqami ko'rsatiladi.",
                "ru": "В целях безопасности не пишите в чат номера паспорта и карты — только в форме бронирования.",
                "en": "For your safety, please don't type passport or card numbers in chat — use the booking form only."}[lang]
        return warn, sug.get("default", FOLLOW_UPS["uz"]["default"])

    photo = photo_reply(question, rooms, lang)
    if photo:
        return photo[0], sug.get("photos", sug["default"])

    # Mehmonxonaga aloqasiz "narx/kurs" savollari (kripto, valyuta, oltin...) — narxlar ro'yxatini emas, mavzudan tashqari javobni beramiz
    if has_word(q, NON_HOTEL_WORDS) and not has_word(q, ["xona", "номер", "room", "mehmonxona", "hotel", "отел", "bron", "booking", "to'l", "tolov", "pay", "оплат"]):
        return OFF_TOPIC_NOTE[lang], sug.get("default", FOLLOW_UPS["uz"]["default"])

    scores = score_intents(q)
    # "Salom, wifi bormi?" — salomlashish/rahmat/xayr so'zi boshqa aniq savol bilan kelsa, aniq savolga javob beramiz
    if len(scores) > 1 and scores[0][1] in ("greeting", "thanks", "bye"):
        scores = [x for x in scores if x[1] not in ("greeting", "thanks", "bye")] or scores
    # "Uy hayvoni bilan kelsam bo'ladimi?" — "kelsam bo'ladimi" umumiy ibora; savolda kech/tun so'zi bo'lmasa va boshqa aniq mavzu
    # (hayvon, bola, ...) bo'lsa, o'sha mavzuga javob beramiz, kechasi kelish haqida emas
    if len(scores) > 1 and scores[0][1] == "late_arrival" and \
            not has_word(q, ["kech", "tun", "night", "late", "поздно", "ночью", "ночь"]):
        scores = [x for x in scores if x[1] != "late_arrival"]
    # "Nonushta soat nechada?" / "Завтрак во сколько?" — "soat nechada" va "во сколько" umumiy vaqt iboralari: savolda check-in/check-out
    # so'zi bo'lmasa va boshqa aniq mavzu (nonushta, restoran...) bo'lsa, o'sha mavzuga javob beramiz
    if len(scores) > 1 and scores[0][1] == "checkin_out" and \
            not any(w in q for w in ["check", "joylash", "kirish", "chiqish", "заезд", "выезд", "регистрац", "ro'yxatdan", "arriv"]):
        scores = [x for x in scores if x[1] != "checkin_out"]
    # "Fitnes zal qayerda?" — faqat umumiy "qayerda" so'zi bilan joylashuv chiqqan bo'lsa, aniq mavzu (zal, nonushta...) muhimroq
    if len(scores) > 1 and scores[0][1] == "location":
        from suhbat.joylashuv import only_generic_location
        if only_generic_location(q):
            scores = [x for x in scores if x[1] != "location"]
    top = scores[0][1] if scores else None
    named_room = find_room(q, rooms)

    # "Prezident kim?" — bu davlat rahbari haqidagi savol, "Prezident lyuksi" xonasi emas: mavzudan tashqari
    if named_room and named_room.get("code") == "PRS" and has_word(q, ["kim", "kimdir", "who", "кто"]) and \
            not has_word(q, ["lyuks", "suite", "xona", "narx", "qancha", "rasm", "room", "price", "номер"]):
        return OFF_TOPIC_NOTE[lang], sug.get("default", FOLLOW_UPS["uz"]["default"])

    # 1) aniq xona nomi aytilgan
    if named_room and top not in ("floors", "documents", "cancel"):
        attr = room_attribute(named_room, q, lang)
        text = attr or room_summary(named_room, lang)
        return text, sug.get("room", sug["default"])

    # 2) qisqa davomiy savol ("narxi qancha?", "va qavati?") — oldingi xonaga murojaat
    prev_room = None
    user_turns = [m for m in history if m.get("role") == "user" and m.get("content") != question][-2:]   # faqat oxirgi 2 ta foydalanuvchi xabari
    for m in reversed(user_turns):
        prev_room = find_room(normalize(m.get("content", "")), rooms)
        if prev_room:
            break
    generic = has_word(q, ["narxlar", "barcha", "hamma", "xonalar", "prices", "all", "цены", "все"])
    if prev_room and not generic and len(q.split()) <= 4:
        attr = room_attribute(prev_room, q, lang)
        if attr:
            return attr, sug.get("room", sug["default"])

    # 3) tavsiya (mehmon soni/narx/talab aytilgan)
    f = filters_from_text(q)
    any_filter = f["guests"] or f["max_price"] or f["amenities"] or f["room_type"] or f["audience"]
    wants_rec = top == "recommend" or (not scores and any_filter) or \
        (top in ("price_all", "cheapest", "business", "couples", "family", "view") and (f["guests"] or f["max_price"]))
    if wants_rec:
        return _recommendation(q, rooms, lang), sug.get("recommend", sug["default"])

    if not top:
        return OFF_TOPIC_NOTE[lang], sug.get("default", FOLLOW_UPS["uz"]["default"])

    # 4) maxsus mavzular — ma'lumotdan hisoblanadi
    cheapest = min(rooms, key=lambda r: r["price_per_night"]) if rooms else None
    priciest = max(rooms, key=lambda r: r["price_per_night"]) if rooms else None
    if top == "cheapest" and cheapest:
        text = {"uz": f"Eng arzon xonamiz — {cheapest['name']}: kechasiga {money(cheapest['price_per_night'])} ({cheapest['size_m2']} m², {cheapest['floors']}-qavat). Nonushta narxga kiritilgan.",
                "ru": f"Самый доступный номер — {cheapest['name']}: {money(cheapest['price_per_night'])} за ночь. Завтрак включён.",
                "en": f"Our cheapest room is {cheapest['name']}: {money(cheapest['price_per_night'])} per night. Breakfast is included."}[lang]
    elif top == "premium" and priciest:
        text = {"uz": f"Eng yuqori toifa — {priciest['name']}: kechasiga {money(priciest['price_per_night'])} ({priciest['size_m2']} m², {priciest['floors']}-qavat; 2 yotoqxona, jakuzi, panoramali manzara).",
                "ru": f"Самый престижный номер — {priciest['name']}: {money(priciest['price_per_night'])} за ночь.",
                "en": f"Our top room is the {priciest['name']}: {money(priciest['price_per_night'])} per night."}[lang]
    elif top == "price_all":
        head = {"uz": "Narxlar (kechasiga, nonushta bilan):\n", "ru": "Цены за ночь (с завтраком):\n", "en": "Prices per night (breakfast included):\n"}[lang]
        text = head + "\n".join(f"• {r['name']} — {money(r['price_per_night'])}" for r in rooms)
    elif top == "airport":
        d = next((x for x in hotel_info.DISTANCES if "aeroport" in x["place"].lower()), None)
        text = _fmt(ANSWERS["airport"][lang] or ANSWERS["airport"]["uz"], airport=d["value"] if d else "~6 km")
    elif top == "location":
        near = "; ".join(f"{x['place']} — {x['value']}" for x in hotel_info.DISTANCES[:3])
        sq = next((x for x in hotel_info.DISTANCES if x["place"].startswith("Amir Temur")), None)
        ap = next((x for x in hotel_info.DISTANCES if "aeroport" in x["place"].lower()), None)
        sq_m = f"{round(sq['km'] * 1000)} м" if sq else "~270 м"
        ap_km = f"{ap['km']:.1f}" if ap else "6"
        text = {"uz": f"{HOTEL['name']}: {HOTEL['address']}. {near}. Xarita va yo'l ko'rsatish — quyida.",
                "ru": f"{HOTEL['name']}: г. Ташкент, Мирабадский район, рядом с площадью Амира Темура (условный адрес учебного проекта). До площади Амира Темура — {sq_m} пешком (~3 мин), до метро ~500 м, до аэропорта ~{ap_km} км по прямой. Карта и маршрут — ниже.",
                "en": f"{HOTEL['name']}: Tashkent, Mirabad district, near Amir Temur Square (sample address for a study project). Amir Temur Square is {sq_m.replace('м', 'm')} away (~3 min on foot), the nearest metro ~500 m, the airport ~{ap_km} km in a straight line. The map and directions are below."}[lang]
    elif top == "view":
        text = (ANSWERS["view"][lang] if lang != "uz" else
                f"Balkonli xonalar (Deluxe, oilaviy xona, kichik lyuks, Prezident lyuksi) {hotel_info.BALCONY_VIEW['direction']} tomonga qaraydi: "
                f"balkondan chap tomonda {hotel_info.BALCONY_VIEW['left']}, o'ng tomonda {hotel_info.BALCONY_VIEW['right']}.")
    elif top == "floors" and has_word(q, ["oila", "oilam", "bola", "family", "farzand", "семь", "дет"]):
        text = ANSWERS["family"][lang] or ANSWERS["family"]["uz"]
    else:
        ans = ANSWERS.get(top, {})
        text = ans.get(lang)
        if text is None:                                           # ru/en tarjimasi yo'q — o'zbekcha javob
            text = LANG_NOTE.get(lang, "") + (ans.get("uz") or OFF_TOPIC_NOTE["uz"])
        h = HOTEL
        prices = {f"p_{r['code']}": r["price_per_night"] for r in rooms}
        text = _fmt(text, stars=h["stars"], floors_above=h["floors_above"], floors_below=h["floors_below"], elevators=h["elevators"],
                    view="", airport="", **prices)
    return text, sug.get(top, sug["default"])


def suggestions_for(question: str, history: Optional[List[dict]] = None, rooms: Optional[list] = None) -> List[str]:
    """AI javob bergan holda ham keyingi savol takliflarini berish uchun."""
    return reply(question, history, rooms or [])[1]


def exact_total(question: str, history: List[dict], rooms: list) -> Optional[str]:
    """Jami narx savoli ("Deluxe 3 kishi 2 kechaga jami qancha?") — javobni AI emas, KOD hisoblaydi (xato bo'lmasligi uchun).
    Xona savolda yoki oldingi 2 ta xabarda aytilgan bo'lishi kerak. Mos kelmasa — None (AI javob beradi)."""
    from suhbat.xonalar import total_price_answer
    lang = session_lang(history or [], question)
    if lang not in ("uz", "ru", "en"):
        return None
    q = normalize(question)
    room = find_room(q, rooms)
    if not room:
        for m in reversed([m for m in (history or []) if m.get("role") == "user" and m.get("content") != question][-2:]):
            room = find_room(normalize(m.get("content", "")), rooms)
            if room:
                break
    return total_price_answer(room, q, lang) if room else None
