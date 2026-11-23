"""
suhbat/xonalar.py — savoldan xona nomini topish va xona haqida qisqa javob tuzish.
"""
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


