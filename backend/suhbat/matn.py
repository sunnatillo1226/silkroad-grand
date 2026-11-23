"""
suhbat/matn.py — matn bilan ishlovchi yordamchi funksiyalar: kichik harfga keltirish, so'z qidirish, tilni taxminan aniqlash.
"""
import re
from typing import List


# ---------------------------------------------------------------------------
# Yordamchi funksiyalar
# ---------------------------------------------------------------------------
def normalize(text: str) -> str:
    """Kichik harf, har xil apostroflarni bitta ' ga keltirish (o‘, o’, oʻ -> o')."""
    t = text.lower()
    for ch in ("‘", "’", "ʻ", "ʼ", "`", "´"):
        t = t.replace(ch, "'")
    return t


def has_word(text: str, words: List[str]) -> bool:
    """Kalit so'z SO'Z BOSHIDAN uchrasa True ("gacha" ichidagi "ac" mos kelmaydi)."""
    return any(re.search(r"(?<!\w)" + re.escape(w), text) for w in words)


def detect_lang(text: str) -> str:
    """Matn tilini taxminan aniqlaydi: 'ru' (kirill), 'en' (ingliz so'zlar ko'p) yoki 'uz'."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "uz"
    cyr = sum("Ѐ" <= c <= "ӿ" for c in letters)
    if cyr / len(letters) > 0.4:
        return "ru"
    t = normalize(text)
    en_words = ["the", "is", "are", "do", "does", "you", "what", "how", "where", "when", "can", "have", "has", "hotel",
                "room", "rooms", "price", "cost", "much", "breakfast", "parking", "book", "booking", "need", "want",
                "please", "hello", "hi", "thanks", "thank", "check", "pets", "wifi", "airport", "cancel", "documents"]
    uz_words = ["bormi", "qancha", "qanday", "kerak", "xona", "narx", "nima", "qayerda", "necha", "uchun", "va",
                "bilan", "mi", "emas", "bor", "yo'q", "iltimos", "salom", "rahmat", "menga", "bizga",
                "soat", "nechada", "nechida", "qachon", "bo'ladimi", "mumkinmi", "kerakmi", "beriladimi", "kiradimi"]
    words = re.findall(r"[a-z']+", t)
    en = sum(w in en_words for w in words)
    uz = sum(w in uz_words for w in words)
    return "en" if en > uz and en >= 1 else "uz"


