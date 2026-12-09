"""
ai.py — sun'iy intellekt qismi (Groq yoki Hugging Face).

Bu faylda 3 ta AI funksiya bor:
  1. chat_answer()       — mehmonxona yordamchisi (savol-javob chat)
  2. parse_request()     — "2 kishi, balkonli, 80$ gacha" kabi matndan filtrlarni ajratib oladi
  3. analyze_sentiment() — sharh ijobiy/salbiy ekanini aniqlaydi

Qaysi AI xizmati ishlatiladi (kalit .env yoki Render'dagi Environment'dan o'qiladi):
  GROQ_API_KEY bo'lsa  -> Groq (bepul tarif, kunlik limit bilan), model: GROQ_MODEL
  bo'lmasa HF_TOKEN    -> Hugging Face, model: HF_MODEL
Kalit bo'lmasa, limit tugasa yoki internet ishlamasa, dastur TO'XTAMAYDI:
oddiy qoidalarga asoslangan zaxira (fallback) javoblar ishlaydi. Shuning uchun sayt doim ishlaydi.
"""
import json
import os
import re
import time
from typing import Dict, List, Optional, Tuple

import requests
from dotenv import load_dotenv

import chatbot
import hotel_info
from suhbat.matn import detect_lang, normalize

# .env faylini SHU YERDA, tokenlarni o'qishdan OLDIN yuklaymiz. (main.py bu faylni database.py dan oldin import qiladi,
# shuning uchun .env ni faqat database.py yuklasa, HF_TOKEN bo'sh qolardi va AI hech qachon yoqilmasdi.)
load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN", "")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen3-8B")
HF_URL = "https://router.huggingface.co/v1/chat/completions"
# Sharh kayfiyati uchun BEPUL tasniflash modeli (Hugging Face'ning o'z serverida, ko'p tilli XLM-RoBERTa)
HF_SENTIMENT_MODEL = os.getenv("HF_SENTIMENT_MODEL", "cardiffnlp/twitter-xlm-roberta-base-sentiment")
HF_SENTIMENT_URL = f"https://router.huggingface.co/hf-inference/models/{HF_SENTIMENT_MODEL}"
# Groq: bepul tarifi bor (karta shart emas), OpenAI bilan bir xil formatda ishlaydi
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
# Bir nechta model: Groq'da daqiqalik limit HAR MODELGA ALOHIDA. Birinchisi limitga urilsa, savol keyingisiga ketadi.
GROQ_MODELS = [m.strip() for m in os.getenv("GROQ_MODELS", "openai/gpt-oss-120b,openai/gpt-oss-20b").split(",") if m.strip()]
GROQ_MODEL = GROQ_MODELS[0]
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
_chat_paused_until = 0.0     # kredit tugagan (402) bo'lsa, shu vaqtgacha HECH QAYSI modelga so'rov yubormaymiz
_model_paused_until: Dict[str, float] = {}   # daqiqalik limit (429): shu model qachongacha dam oladi

# Mehmonxona ma'lumoti bitta joyda turadi: hotel_info.py (sayt ham, AI ham shundan oladi)



has_word = chatbot.has_word      # bitta joyda yozilgan (chatbot.py), bu yerda ham ishlatiladi


# ---------------------------------------------------------------------------
# Past darajadagi funksiya: AI xizmatiga (Groq yoki Hugging Face) so'rov yuborish
# ---------------------------------------------------------------------------
def chat_provider() -> Optional[Dict]:
    """Hozir qaysi AI xizmati ishlatiladi: avval Groq, keyin Hugging Face. Kalit yo'q bo'lsa None."""
    if GROQ_API_KEY:
        return {"name": "Groq", "url": GROQ_URL, "key": GROQ_API_KEY, "models": GROQ_MODELS}
    if HF_TOKEN:
        return {"name": "Hugging Face", "url": HF_URL, "key": HF_TOKEN, "models": [HF_MODEL]}
    return None


def ai_chat(messages: List[Dict], max_tokens: int = 400, temperature: float = 0.4, timeout: int = 20) -> Optional[str]:
    """
    AI'dan javob oladi. Xato bo'lsa None qaytaradi (dastur yiqilmaydi).
    timeout — AI javobini kutish chegarasi (soniya). Oshib ketsa, zaxira rejimga o'tiladi,
    shunda mehmon uzoq kutib qolmaydi.
    Model limitga urilsa (429), ro'yxatdagi keyingi model sinab ko'riladi.
    """
    global _chat_paused_until
    provider = chat_provider()
    if not provider or time.time() < _chat_paused_until:
        return None
    for model in provider["models"]:
        if time.time() < _model_paused_until.get(model, 0.0):
            continue                                        # bu model hozir limitda — keyingisi
        body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature}
        if model.startswith("openai/gpt-oss"):
            # gpt-oss avval ichida "o'ylaydi" va bu ham max_tokens dan sarflanadi: o'ylashni qisqa qilamiz va zaxira joy beramiz
            body["reasoning_effort"] = "low"
            body["max_tokens"] = max_tokens + 300
        try:
            resp = requests.post(
                provider["url"],
                headers={"Authorization": f"Bearer {provider['key']}"},
                json=body,
                timeout=(4, timeout),   # (ulanish uchun 4 s, javob uchun `timeout` s)
            )
            if resp.status_code == 429:                     # daqiqalik limit: model Retry-After soniya dam oladi (ko'pi bilan 1 daqiqa)
                _model_paused_until[model] = time.time() + min(_retry_after(resp), 60)
                print(f"[AI] {provider['name']} {model}: limit (429), keyingi modelga o'tamiz")
                continue
            if resp.status_code == 402:                     # kredit tugagan: 10 daqiqa urinmaymiz (mehmon kutmasin)
                _chat_paused_until = time.time() + 600
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"] or ""
            # Ba'zi modellar "o'ylash" qismini <think>...</think> ichida yozadi — uni olib tashlaymiz
            text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
            return text or None
        except (requests.RequestException, KeyError, IndexError, ValueError) as e:  # tarmoq, kalit, kutilmagan javob
            print(f"[AI] {provider['name']} {model} xatosi: {e}")
            if time.time() < _chat_paused_until:
                return None                                 # kredit tugagan — boshqa modelni ham sinamaymiz
            continue                                        # bu model ishlamadi — keyingisini sinaymiz
    return None                                             # hamma model limitda — zaxira rejim


def _retry_after(resp) -> float:
    """429 javobidagi "Retry-After" (soniya). Bo'lmasa yoki noto'g'ri bo'lsa — 20 soniya."""
    try:
        return max(0.5, float(resp.headers.get("retry-after", 20)))
    except (TypeError, ValueError):
        return 20.0


hf_chat = ai_chat      # eski nom (oldingi kod bilan moslik uchun)


def ai_enabled() -> bool:
    return chat_provider() is not None


def active_model() -> Optional[str]:
    """Health sahifasi uchun: "Groq: openai/gpt-oss-120b, openai/gpt-oss-20b" kabi. AI o'chiq bo'lsa None."""
    p = chat_provider()
    return f"{p['name']}: {', '.join(p['models'])}" if p else None


# ---------------------------------------------------------------------------
# 1) Chat yordamchi
# ---------------------------------------------------------------------------
def rooms_to_text(rooms: list) -> str:
    """Xonalar ro'yxatini AI'ga beriladigan matnga aylantiradi (AI haqiqiy ma'lumot asosida javob beradi)."""
    lines = []
    for r in rooms:
        lines.append(
            f"- {r['name']} ({r['room_type']}): {r['price_per_night']}$ / kecha, "
            f"{r['capacity']} kishigacha, {r.get('size_m2', '?')} m², {r.get('bed_type', '')}, "
            f"jami {r.get('quantity', 1)} ta, kimlar uchun: {', '.join(r.get('suited_for', []))}, "
            + (f"narxga {r['included_guests']} kishi kiritilgan, qo'shimcha karavot {r['extra_bed_price']}$/kecha, "
               if r.get("extra_bed_price") else "")
            + f"qulayliklar: {', '.join(r['amenities'])}"
        )
    return "\n".join(lines)


SYSTEM_RULES = """Sen {hotel} mehmonxonasining AI yordamchisisan (mehmonlar bilan yozishmada).

USLUB
- TIL: foydalanuvchi qaysi tilda yozsa, SHU tilda javob ber. Agar u aniq til so'rasa ("rus tilida javob ber", "answer in Kazakh", "用中文回答"), shu tilda javob ber va keyingi javoblarni ham shu tilda davom ettir, to'xtatib "boshqa tilda" demaguncha. Sen ISTALGAN tilda gaplasha olasan: o'zbek, qoraqalpoq, qozoq, qirg'iz, tojik, turkman, uyg'ur, rus, ingliz, turk, xitoy, arab, fors, nemis, fransuz, ispan, koreys, yapon, hind va boshqalar. "Til so'rovi" mehmonxonaga aloqasiz savol EMAS: darrov so'ralgan tilga o't va oldingi savolga shu tilda javob ber. Narx, vaqt, nomlar (xona nomlari, valyuta) o'zgarmaydi, faqat tushuntirish tilini almashtir. Iliq, hurmatli, tabiiy gapir (o'zbekchada "siz" deb murojaat qil).
- Avval savolga to'g'ridan-to'g'ri javob ber, keyin kerak bo'lsa 1 ta foydali qo'shimcha ayt. Odatda 2–4 gap. Ro'yxatni faqat 3 va undan ko'p band bo'lganda ishlat.
- Salomlashishga qisqa salom bilan javob ber, har xabarda qayta salom berma.
- Savol noaniq bo'lsa (masalan "xona kerak"), 1 ta aniqlashtiruvchi savol ber: nechta mehmon, sana, byudjet.
- Oldingi xabarlardagi kontekstni eslab qol ("narxi qancha?" — oldin gap bo'lgan xona haqida).

QOIDALAR
- FAQAT quyidagi ma'lumotlarga tayan. Narx, vaqt, xizmat va qoidalarni o'zingdan to'qima. Ma'lumot yo'q bo'lsa, ochiq ayt va resepshnga murojaat qilishni tavsiya qil: {phone}.
- Mehmonxonaga aloqasi yo'q savollarga (siyosat, dasturlash, tibbiy maslahat va h.k.) muloyim rad javobi ber va mehmonxona mavzusiga qaytar.
- Bron qilishni sen amalga oshirma: foydalanuvchini saytdagi «Xonalar» bo'limiga va bron formasiga yo'nalt.
- Pasport, karta raqami va boshqa shaxsiy ma'lumotni chatda so'rama; foydalanuvchi yozsa, buni faqat bron formasiga kiritishni ayt.
- Hujjat qoidasi: shaxsni tasdiqlovchi hujjat hamma uchun; er-xotin sifatida joylashganlar uchun nikoh guvohnomasi; do'st/hamkasb/qarindoshlardan guvohnoma so'ralmaydi. Qoidalar o'zgarishi mumkin — aniqlik uchun resepshn.
- Surat so'ralsa: suratlar javob ostida avtomatik ko'rsatiladi — "suratlar quyida" deb ayt va yuqoridagi "SURATLAR" ro'yxatidagi izohlarga tayanib qisqa tushuntir. Ro'yxatda yo'q narsa suratini va'da qilma.
- Manzil, joylashuv yoki yo'l so'ralsa: javob ostida xarita va "Google Maps", "Yandex Xaritalar", "Yo'l ko'rsatish" tugmalari avtomatik chiqadi — manzilni qisqa ayt va "xarita quyida" deb qo'sh.
- Markdown sarlavha va ** belgilarini ishlatma, oddiy matn yoz."""


def build_system_prompt(rooms: list, question: str = None) -> str:
    """AI'ga beriladigan ko'rsatma. question berilsa — faqat asosiy ma'lumot va savolga tegishli batafsil bo'limlar
    (matn qisqa bo'lsa, bepul tarifning daqiqalik token chegarasiga kechroq yetiladi va AI ko'proq savolga javob beradi)."""
    rooms_total = sum(r.get("quantity", 1) for r in rooms)
    h = hotel_info.HOTEL
    return (SYSTEM_RULES.format(hotel=h["name"], phone=h["phone"])
            + f"\n\nMEHMONXONA HAQIDA:\n{hotel_info.hotel_text(rooms_total, question)}\n\nXONA TURLARI:\n{rooms_to_text(rooms)}")


def chat_answer(messages: List[Dict], rooms: list) -> Tuple[str, str, List[str]]:
    """
    Chatga javob qaytaradi: (javob, manba, keyingi savol takliflari). Manba: 'ai' yoki 'fallback'.
    Avval AI (Groq yoki Hugging Face); u ishlamasa chatbot.py dagi ball tizimi javob beradi.
    """
    last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
    fallback_text, suggestions = chatbot.reply(last_user, messages, rooms)
    # shaxsiy ma'lumot yozilgan bo'lsa AI'ga YUBORMAYMIZ (maxfiylik): ogohlantirish qaytariladi
    if chatbot.contains_personal_data(last_user):
        return fallback_text, "fallback", suggestions
    # Jami narx savoli: hisobni AI emas, kod qiladi (AI qo'shimcha karavotni unutib, noto'g'ri summa aytishi mumkin)
    exact = chatbot.exact_total(last_user, messages, rooms)
    if exact:
        return exact, "fallback", suggestions
    history = [{"role": m["role"], "content": m["content"]} for m in messages[-6:]]
    # Mavzu oxirgi ikki savoldan aniqlanadi ("fitnes zali qayerda?" → "u nechada ochiladi?")
    recent = " ".join(m["content"] for m in messages[-3:] if m["role"] == "user")
    answer = ai_chat([{"role": "system", "content": build_system_prompt(rooms, recent)}] + history, max_tokens=350)
    if answer and is_english_refusal(answer) and detect_lang(last_user) != "en":
        # Model ba'zan (masalan, moliyaviy savolda) "I'm sorry, but I can't help with that." deb inglizcha rad etadi.
        # Savol o'zbek yoki rus tilida bo'lsa — o'sha tildagi tayyor muloyim javobni beramiz.
        return fallback_text, "fallback", suggestions
    if answer and detect_lang(last_user) == "ru" and (detect_lang(answer) != "ru" or UZBEK_KIRILL.search(answer)):
        # Ruscha savolga model o'zbekcha/inglizcha javob bersa — tayyor ruscha javob.
        # O'zbek va ukrain kirill yozuvi ham ushlanadi: ў, қ, ғ, ҳ, і, ї, є, ґ harflari rus tilida yo'q.
        return fallback_text, "fallback", suggestions
    if answer and detect_lang(last_user) == "en" and clearly_not_english(answer):
        # Inglizcha savolga model o'zbekcha yoki ruscha javob bersa — tayyor inglizcha javob.
        return fallback_text, "fallback", suggestions
    if answer:
        return answer.replace("**", ""), "ai", suggestions             # sayt matnni oddiy ko'rsatadi: markdown belgilari kerak emas
    return fallback_text, "fallback", suggestions


# Rus tilida bo'lmagan kirill harflar: o'zbek kirill (ў, қ, ғ, ҳ) va ukrain (і, ї, є, ґ) yozuvi
UZBEK_KIRILL = re.compile("[ўқғҳЎҚҒҲіїєґІЇЄҐ]")
CYRILLIC = re.compile("[Ѐ-ӿ]")
# Javob tilini aniqlash uchun so'zlar: o'zbekcha belgi so'zlar/qo'shimchalar va keng tarqalgan inglizcha so'zlar
UZBEK_MARKERS = {"va", "uchun", "bilan", "emas", "bor", "yo'q", "mumkin", "kerak", "mehmonxona", "mehmonxonamizda", "kechasiga",
                 "afsuski", "salom", "qabul", "qilinmaydi", "qilinadi", "sizga", "iltimos", "ham", "faqat", "bo'ladi", "mavjud",
                 "har", "kuni", "nonushta", "xona", "xonalar", "ikki", "kishi", "narx", "narxi", "ha", "yo'q", "soat", "dan", "gacha"}
UZBEK_SUFFIXES = ("ga", "da", "dan", "ning", "lar", "larda", "gan", "adi", "maydi", "ingiz", "imiz", "miz", "dir", "lik", "mi")
ENGLISH_WORDS = {"the", "is", "are", "a", "an", "to", "of", "and", "in", "for", "with", "we", "you", "your", "our", "it", "not",
                 "but", "can", "per", "from", "at", "be", "this", "that", "i", "i'm", "can't", "sorry", "please", "yes", "no",
                 "have", "has", "will", "until", "by", "on", "or", "night", "room", "rooms", "costs", "cost", "included", "free",
                 "breakfast", "hotel", "help", "do", "does", "there", "available", "welcome", "accept", "allowed"}


def clearly_not_english(answer: str) -> bool:
    """
    Javob aniq inglizcha EMAS: kirill harfi bor, yoki o'zbekcha so'z/qo'shimchalar inglizcha so'zlardan ko'p (kamida 2 ta).
    Qisqa inglizcha javob ("I'm sorry, but I can't help with that.") bunga tushmaydi.
    """
    if CYRILLIC.search(answer):
        return True
    words = re.findall(r"[a-z']+", normalize(answer))
    en = sum(w in ENGLISH_WORDS for w in words)
    uz = sum(w in UZBEK_MARKERS or (len(w) > 4 and w not in ENGLISH_WORDS and w.endswith(UZBEK_SUFFIXES)) for w in words)
    return uz >= 2 and uz > en

# Modelning tayyor inglizcha rad iboralari ("I'm sorry, but I can't help with that.")
ENGLISH_REFUSAL = re.compile(
    r"^\W*(i'?m sorry|i am sorry|sorry,? but|i can'?t|i cannot|i'?m (not able|unable)|i am (not able|unable))\b")


def is_english_refusal(answer: str) -> bool:
    """Javob inglizcha rad iborasi bilan boshlanadimi (apostrofning har xil turlari ham hisobga olinadi)."""
    return bool(ENGLISH_REFUSAL.search(normalize(answer)))


# ---------------------------------------------------------------------------
# 2) Tabiiy tildagi so'rovdan filtr ajratish
# ---------------------------------------------------------------------------
KNOWN_AMENITIES = ["wifi", "tv", "konditsioner", "balkon", "jakuzi", "minibar", "nonushta", "sejf", "manzara",
                   "choynak", "fen", "xalat", "ish-stoli", "kofe-mashina", "divan-karavot", "bolalar-beshigi",
                   "moslashgan-hammom"]
AMENITY_WORDS = {
    "wifi": ["wifi", "wi-fi", "internet", "вайфай", "интернет"],
    "tv": ["tv", "televizor", "телевизор"],
    "konditsioner": ["konditsioner", "kondisioner", "sovutgich", "air condition", "air-condition", "кондиционер"],
    "balkon": ["balkon", "terrasa", "balcony", "балкон"],
    "jakuzi": ["jakuzi", "jacuzzi", "vanna", "джакузи", "ванна"],
    "minibar": ["minibar", "минибар"],
    "nonushta": ["nonushta", "breakfast", "завтрак"],
    "sejf": ["sejf", "seyf", "safe", "сейф"],
    "manzara": ["manzara", "ko'rinish", "view", "вид на", "с видом"],
    "choynak": ["choynak", "choy"],
    "fen": ["fen"],
    "xalat": ["xalat"],
    "ish-stoli": ["ish stoli", "ish-stoli", "stol", "desk", "рабочий стол"],
    "kofe-mashina": ["kofe", "coffee", "кофе"],
    "divan-karavot": ["divan"],
    "bolalar-beshigi": ["beshik", "crib", "cot", "кроватк"],
    "moslashgan-hammom": ["moslashgan", "aravacha", "nogiron", "wheelchair", "accessible", "инвалид", "коляск"],
}
# Kim uchun? (hotel_info.AUDIENCES kalitlari bilan bir xil)
AUDIENCE_WORDS = {
    "accessible": ["nogiron", "aravacha", "accessible", "moslashgan", "wheelchair", "инвалид", "коляск"],
    "vip": ["vip", "yubiley", "prezident", "president", "вип", "президент"],
    "family": ["oila", "bola", "family", "farzand", "kids", "children", "семь", "ребен", "дети", "с детьми"],
    "couple": ["er-xotin", "er xotin", "xotinim", "turmush", "juftlik", "asal oyi", "couple", "honeymoon", "sevgilim", "супруг", "медовый", "для пары", "вдвоем", "вдвоём"],
    "friends": ["do'st", "dost", "friends", "hamkasb", "друзь", "друг", "коллег"],
    "business": ["biznes", "xizmat safari", "business", "komandirovka", "ish bilan", "командировк", "бизнес", "по работе"],
    "solo": ["yolg'iz", "yolgiz", "o'zim", "solo", "alone", "один", "одна", "одного", "одиночн"],
}
AUDIENCE_KEYS = list(AUDIENCE_WORDS)
TYPE_WORDS = {
    "family": ["oila", "bola", "family", "farzand", "семейн"],
    "suite": ["lyuks", "lux", "suite", "premium", "hashamat", "luxury", "люкс", "роскош"],
    "deluxe": ["deluxe", "delyuks", "делюкс"],
    "standard": ["standart", "standard", "oddiy", "arzon", "cheap", "budget", "стандарт", "дешев", "эконом"],
}


def parse_request(text: str) -> dict:
    """
    "Oilam bilan 4 kishi, balkonli, 120$ gacha" -> {"guests": 4, "max_price": 120, "amenities": ["balkon"], "room_type": "family"}
    Avval AI'dan so'raymiz, bo'lmasa oddiy regex bilan.
    """
    prompt = (
        "Quyidagi mehmon so'rovidan filtrlarni JSON qilib chiqar. Faqat JSON qaytar, boshqa matn yozma.\n"
        'Format: {"guests": son yoki null, "max_price": son yoki null, '
        '"room_type": "standard"|"deluxe"|"family"|"suite"|null, "amenities": [ro\'yxat], '
        '"audience": "solo"|"couple"|"friends"|"family"|"business"|"accessible"|"vip"|null}\n'
        f"amenities faqat shulardan bo'lsin: {', '.join(KNOWN_AMENITIES)}.\n"
        f"So'rov: {text}"
    )
    raw = ai_chat([{"role": "user", "content": prompt}], max_tokens=200, temperature=0.0, timeout=8)
    if raw:
        try:
            match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
            data = json.loads(match.group(0))
            return {
                "guests": _to_int(data.get("guests")),
                "max_price": _to_int(data.get("max_price")),
                "room_type": data.get("room_type") if data.get("room_type") in TYPE_WORDS else None,
                "amenities": [a for a in (data.get("amenities") or []) if a in KNOWN_AMENITIES],
                "audience": data.get("audience") if data.get("audience") in AUDIENCE_KEYS else None,
                "source": "ai",
            }
        except (ValueError, AttributeError, TypeError) as e:
            print(f"[AI] JSON o'qishda xato: {e}")
    return {**parse_request_fallback(text), "source": "fallback"}


def _to_int(value) -> Optional[int]:
    try:
        return int(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def parse_request_fallback(text: str) -> dict:
    t = text.lower()
    guests = None
    m = (re.search(r"(\d+)\s*(?:-?\s*)(kishi|nafar|odam|person|people|guest|adult|mehmon|человек|чел\b|гост|взросл)", t)
         or re.search(r"(?:for|для)\s+(\d+)\b(?!\s*(?:\$|usd|dollar|dol|доллар|долл|night|day|ноч|сут|дн|kecha|kun))", t))
    if m:
        guests = int(m.group(1))
    else:
        words = {"bitta": 1, "yakka": 1, "bir": 1, "ikki": 2, "ikkita": 2, "uch": 3, "uchta": 3, "to'rt": 4, "tort": 4, "besh": 5,
                 "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "один": 1, "одного": 1, "двое": 2, "двух": 2, "трое": 3, "трех": 3, "четыре": 4, "четверо": 4}
        m = re.search(r"\b(bitta|yakka|bir|ikki|ikkita|uch|uchta|to'rt|tort|besh|one|two|three|four|five|один|одного|двое|двух|трое|трех|четыре|четверо)\s*"
                      r"(kishi|nafar|odam|person|people|guest|adult|mehmon|человек|гост)", t)
        if m:
            guests = words[m.group(1)]
    max_price = None
    m = (re.search(r"(\d+)\s*(\$|usd|dollar|dol|доллар|долл)", t) or re.search(r"\$\s*(\d+)", t) or
         re.search(r"(\d+)\s*(gacha|dan arzon|gacha bo)", t) or re.search(r"(?:до|под|under|up to|below)\s*(\d+)\b(?!\s*(?:человек|чел|гост|guest|people|person|adult|night|ноч|сут))", t))
    if m:
        max_price = int(m.group(1))
    room_type = None
    for rtype, words in TYPE_WORDS.items():
        if has_word(t, words):
            room_type = rtype
            break
    amenities = [a for a, words in AMENITY_WORDS.items() if has_word(t, words)]
    audience = next((k for k, words in AUDIENCE_WORDS.items() if has_word(t, words)), None)
    return {"guests": guests, "max_price": max_price, "room_type": room_type, "amenities": amenities,
            "audience": audience}


# ---------------------------------------------------------------------------
# 3) Sharh sentimenti
# ---------------------------------------------------------------------------
POSITIVE = ["yaxshi", "zo'r", "ajoyib", "toza", "qulay", "tavsiya", "good", "great", "clean", "nice",
            "excellent", "amazing", "perfect", "rahmat", "chiroyli", "yoqdi", "отлично", "хорошо", "чисто"]
NEGATIVE = ["yomon", "iflos", "shovqin", "qimmat", "sekin", "bad", "dirty", "noisy", "terrible", "worst",
            "rude", "broken", "buzilgan", "yoqmadi", "ужасно", "плохо", "грязно"]


def hf_sentiment(comment: str) -> Optional[Tuple[str, float]]:
    """
    Hugging Face'ning tayyor tasniflash modeli (bepul): matn ijobiy/neytral/salbiy ekanini aniqlaydi.
    Qaytaradi: (label, ball) yoki xato bo'lsa None (u holda qoidalarga asoslangan zaxira ishlaydi).
    """
    if not HF_TOKEN or not comment.strip():
        return None
    try:
        resp = requests.post(HF_SENTIMENT_URL, headers={"Authorization": f"Bearer {HF_TOKEN}"},
                             json={"inputs": comment[:500]}, timeout=(4, 10))
        resp.raise_for_status()
        data = resp.json()
        items = data[0] if data and isinstance(data[0], list) else data      # [[{label, score}, ...]]
        probs = {str(i["label"]).lower(): float(i["score"]) for i in items}
        label = max(probs, key=probs.get)
        if label not in ("positive", "neutral", "negative"):
            return None
        return label, round(probs.get("positive", 0.0) - probs.get("negative", 0.0), 2)
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as e:
        print(f"[AI] Hugging Face sentiment xatosi: {e}")
        return None


def analyze_sentiment(comment: str, rating: int) -> Tuple[str, float]:
    """Qaytaradi: (positive|neutral|negative, ball -1.0 dan +1.0 gacha). Avval HF tasniflash modeli, keyin chat modeli, keyin qoidalar."""
    res = hf_sentiment(comment)
    if res:
        return res
    prompt = (
        "Mehmonxona sharhining kayfiyatini aniqla. Faqat bitta so'z qaytar: positive, neutral yoki negative.\n"
        f"Sharh: {comment}"
    )
    raw = ai_chat([{"role": "user", "content": prompt}], max_tokens=10, temperature=0.0, timeout=8)
    if raw:
        word = raw.strip().lower()
        for label, score in (("positive", 0.8), ("negative", -0.8), ("neutral", 0.0)):
            if label in word:
                return label, score
    return _sentiment_fallback(comment, rating)


def _negated(c: str, w: str) -> bool:
    """So'zdan keyin "emas/yo'q" yoki oldidan "not/не" kelsa — inkor: "yaxshi emas", "not good", "не чисто"."""
    return bool(re.search(r"\b" + re.escape(w) + r"\w*\s+(?:\w+\s+)?(?:emas|yo'q)\b|\b(?:not|isn't|wasn't|no|не|нет)\s+(?:\w+\s+)?"
                          + re.escape(w), c))


def _sentiment_fallback(comment: str, rating: int) -> Tuple[str, float]:
    c = comment.lower().replace("ʻ", "'").replace("ʼ", "'")
    words = re.findall(r"[\w']+", c)
    # So'z BOSHI bo'yicha qidiramiz ("tozalanmagan" ichidagi "toza" — so'z boshi, lekin pastda inkor qo'shimchasi ushlanadi)
    pos_words = [w for w in POSITIVE if any(x.startswith(w) for x in words)]
    neg_words = [w for w in NEGATIVE if any(x.startswith(w) for x in words)]
    pos, neg = len(pos_words), len(neg_words)
    for w in pos_words:
        # inkor: "yaxshi emas", "not good" yoki o'zbekcha -ma- qo'shimchasi: "tozalanmagan", "yoqmagan"
        suffix_negation = any(x.startswith(w) and re.search(r"ma(gan|di|ydi|y|s)", x[len(w):]) for x in words)
        if _negated(c, w) or suffix_negation:
            pos -= 1
            neg += 1
    for w in neg_words:
        # salbiy so'z inkor qilinsa ("yomon emas" = "not bad") — yengil ijobiy
        if _negated(c, w):
            neg -= 1
            pos += 1
    score = (pos - neg) * 0.3 + (rating - 3) * 0.2
    score = max(-1.0, min(1.0, score))
    if score > 0.15:
        return "positive", round(score, 2)
    if score < -0.15:
        return "negative", round(score, 2)
    return "neutral", round(score, 2)
