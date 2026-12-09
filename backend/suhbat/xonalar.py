"""
suhbat/xonalar.py — savoldan xona nomini topish va xona haqida qisqa javob tuzish.
"""
import re
from typing import Optional

from suhbat.matn import has_word, normalize
from suhbat.tillar import money

# ---------------------------------------------------------------------------
# Xonalar: nomlar va tavsif
# ---------------------------------------------------------------------------
ROOM_ALIASES = {
    "SGL": ["single", "singl", "yakka xona", "bir kishilik", "1 kishilik", "сингл", "одноместн"],
    "DBL": ["double", "dabl", "ikki kishilik", "дабл", "двухместн"],
    "TWN": ["twin", "tvin", "ikki karavotli", "2 karavotli", "твин"],
    "ACC": ["accessible", "moslashgan xona", "moslashgan", "аксессибл"],
    "DLX": ["deluxe", "hashamatli", "delyuks", "deluks", "делюкс", "де-люкс"],
    "FAM": ["family xona", "family", "oilaviy xona", "семейн", "фэмили"],
    "JSU": ["junior", "kichik lyuks", "yunior", "джуниор", "полулюкс"],
    "PRS": ["prezident lyuksi", "prezident", "president", "presidential", "президентск"],
}


def find_room(text: str, rooms: list) -> Optional[dict]:
    """Matnda xona nomi bormi? Bo'lsa — o'sha xona (dict)."""
    t = normalize(text)
    for code, words in ROOM_ALIASES.items():
        if has_word(t, words):
            return next((r for r in rooms if r.get("code") == code), None)
    return None


def room_summary(r: dict, lang: str) -> str:
    amen = ", ".join(r["amenities"][:6])
    if lang == "uz":
        return (f"{r['name']} ({r['code']}): {money(r['price_per_night'])}/kecha, {r['size_m2']} m², {r['bed_type']}, "
                f"{r['capacity']} kishigacha, {r['floors']}-qavat, ko'rinishi: {r['view']}. Jami {r['quantity']} ta xona.\n"
                f"Qulayliklar: {amen}. {r['description']}")
    if lang == "ru":
        return (f"{r['name']} ({r['code']}): {money(r['price_per_night'])} за ночь, {r['size_m2']} м², до {r['capacity']} гостей, "
                f"этаж {r['floors']}. Удобства: {amen}. Подробности и фото — в разделе «Номера» на сайте.")
    return (f"{r['name']} ({r['code']}): {money(r['price_per_night'])} per night, {r['size_m2']} m², up to {r['capacity']} guests, "
            f"floor {r['floors']}, {r['bed_type']}. Amenities: {amen}. See photos in the Rooms section.")


def room_attribute(r: dict, q: str, lang: str) -> Optional[str]:
    """Xona haqida aniq savol bo'lsa (narx/hajm/qavat/karavot/sig'im) — faqat shuni qaytaradi."""
    n = r["name"]
    if has_word(q, ["nechta bor", "nechta xona", "nechtasi", "how many", "сколько номеров", "сколько их"]):
        return {"uz": f"{n}: mehmonxonada jami {r['quantity']} ta shunday xona bor ({r['floors']}-qavat).",
                "ru": f"{n}: всего {r['quantity']} таких номеров (этаж {r['floors']}).",
                "en": f"There are {r['quantity']} rooms of this type ({n}, floor {r['floors']})."}[lang]
    total = total_price_answer(r, q, lang)
    if total:
        return total
    if has_word(q, ["narx", "qancha", "necha pul", "price", "cost", "how much", "цена", "сколько", "стоит"]):
        return {"uz": f"{n} — kechasiga {money(r['price_per_night'])}.",
                "ru": f"{n} — {money(r['price_per_night'])} за ночь.",
                "en": f"{n} costs {money(r['price_per_night'])} per night."}[lang]
    if has_word(q, ["qavat", "etaj", "floor", "этаж"]):
        return {"uz": f"{n} {r['floors']}-qavatda joylashgan.", "ru": f"{n} находится на {r['floors']} этаже.",
                "en": f"{n} is on floor {r['floors']}."}[lang]
    if has_word(q, ["kattal", "m2", "m²", "kvadrat", "size", "площадь", "размер", "razmer"]):
        return {"uz": f"{n} maydoni {r['size_m2']} m².", "ru": f"Площадь {n} — {r['size_m2']} м².",
                "en": f"{n} is {r['size_m2']} m²."}[lang]
    if has_word(q, ["karavot", "yotoq", "bed", "кровать", "кровати"]):
        return {"uz": f"{n}: {r['bed_type']}.", "ru": f"{n}: {r['bed_type']}.", "en": f"{n}: {r['bed_type']}."}[lang]
    if has_word(q, ["necha kishi", "sig'adi", "sigadi", "kishilik", "capacity", "guests", "сколько человек", "вмещ"]):
        return {"uz": f"{n} {r['capacity']} kishigacha sig'adi.", "ru": f"{n} вмещает до {r['capacity']} гостей.",
                "en": f"{n} fits up to {r['capacity']} guests."}[lang]
    return None


def total_price_answer(r: dict, q: str, lang: str) -> Optional[str]:
    """"Deluxe 3 kishi 2 kechaga jami qancha?" — jami narxni KOD hisoblaydi (qo'shimcha karavot bilan, server ham
    shunday hisoblaydi: services.calc_total). Savolda kechalar soni va narx so'zi bo'lmasa — None."""
    n = r["name"]
    # so'z bilan yozilgan sonlar ham tushuniladi: "uch kishi, ikki kecha", "две ночи", "three nights"
    sonlar = {"bir": 1, "ikki": 2, "uch": 3, "to'rt": 4, "tort": 4, "besh": 5, "olti": 6, "yetti": 7, "one": 1, "two": 2,
              "three": 3, "four": 4, "five": 5, "одн": 1, "две": 2, "два": 2, "двух": 2, "трех": 3, "трёх": 3, "три": 3, "четыр": 4, "пят": 5}
    for soz, raqam in sonlar.items():
        q = re.sub(r"\b" + soz + r"\w*(?=\s+(?:ta\s+)?(?:kecha|kun|kishi|mehmon|night|guest|people|person|ноч|сут|человек|гост))", str(raqam), q)
    nights = re.search(r"(\d+)\s*(?:ta\s*)?(?:kecha|kun|night|ноч|сут)", q)
    if not (nights and has_word(q, ["narx", "qancha", "jami", "necha pul", "price", "cost", "how much", "total", "цена", "сколько", "стоит", "итого"])):
        return None
    k = min(int(nights.group(1)), 30)
    g = re.search(r"(\d+)\s*(?:ta\s*)?(?:kishi|mehmon|guest|people|person|человек|гост)", q)
    guests = min(int(g.group(1)), r["capacity"]) if g else 1
    extra = max(0, guests - r.get("included_guests", r["capacity"])) if r.get("extra_bed_price") else 0
    per = r["price_per_night"] + extra * r.get("extra_bed_price", 0)
    bed = {"uz": f" (xona {money(r['price_per_night'])} + qo'shimcha karavot {money(r['extra_bed_price'])})",
           "ru": f" (номер {money(r['price_per_night'])} + доп. кровать {money(r['extra_bed_price'])})",
           "en": f" (room {money(r['price_per_night'])} + extra bed {money(r['extra_bed_price'])})"}[lang] if extra else ""
    return {"uz": f"{n}, {guests} kishi, {k} kecha: {k} × {money(per)}{bed} = jami {money(k * per)}. Nonushta narxga kiritilgan.",
            "ru": f"{n}, {guests} гост., {k} ноч.: {k} × {money(per)}{bed} = итого {money(k * per)}. Завтрак включён.",
            "en": f"{n}, {guests} guest(s), {k} night(s): {k} × {money(per)}{bed} = {money(k * per)} total. Breakfast included."}[lang]
