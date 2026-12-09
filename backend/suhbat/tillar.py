"""
suhbat/tillar.py — ko'p tillilik: til almashtirish buyrug'i, suhbat tili, qo'shimcha tillar uchun izohlar.
"""
import re
from typing import Dict, List, Optional

import hotel_info
from suhbat.matn import detect_lang, normalize

# ---------------------------------------------------------------------------
# Ko'p tillilik.
# To'liq tarjima qilingan javoblar faqat o'zbek/rus/ingliz tillarida (zaxira rejim). AI yoqilgan bo'lsa (GROQ_API_KEY),
# AI istalgan tilda javob beradi (ai.py SYSTEM_RULES). AI yo'q paytda boshqa tillar uchun: shu tilda qisqa izoh
# ("hozir to'liq javob bera olmayman") + javobning rus/ingliz variantini beramiz.
# ---------------------------------------------------------------------------
EXTRA_LANGS = {
    "kk": {"uz": "qozoq", "en": "kazakh", "ru": ["по-казахски", "на казахском"], "native": ["қазақша", "қазақ тілінде"], "body": "ru",
           "intro": "Кешіріңіз, қазір мен жеңілдетілген режимде жұмыс істеймін және бұл тілде толық жауап бере алмаймын.", "label": "Төменде орыс тіліндегі жауап:"},
    "ky": {"uz": "qirg'iz", "en": "kyrgyz", "ru": ["по-киргизски", "на киргизском"], "native": ["кыргызча", "кыргыз тилинде"], "body": "ru",
           "intro": "Кечиресиз, азыр мен жөнөкөйлөтүлгөн режимде иштейм, ошондуктан бул тилде толук жооп бере албайм.", "label": "Төмөндө орус тилиндеги жооп:"},
    "tg": {"uz": "tojik", "en": "tajik", "ru": ["по-таджикски", "на таджикском"], "native": ["тоҷикӣ", "бо забони тоҷикӣ"], "body": "ru",
           "intro": "Бубахшед, ҳоло ман дар реҷаи оддӣ кор мекунам ва ба ин забон пурра ҷавоб дода наметавонам.", "label": "Дар зер ҷавоб ба забони русӣ:"},
    "tk": {"uz": "turkman", "en": "turkmen", "ru": ["по-туркменски", "на туркменском"], "native": ["türkmençe", "türkmen dilinde"], "body": "ru",
           "intro": "Bagyşlaň, häzir men ýönekeýleşdirilen režimde işleýärin we bu dilde doly jogap berip bilemok.", "label": "Aşakda rus dilinde jogap:"},
    "kaa": {"uz": "qoraqalpoq", "en": "karakalpak", "ru": ["по-каракалпакски", "на каракалпакском"], "native": ["qaraqalpaqsha", "qaraqalpaq tilinde"], "body": "ru",
            "intro": "Keshiredi, házir men ápiwayılastırılǵan rejimde isleymen hám bul tilde tolıq juwap bere almayman.", "label": "Tómende rus tilindegi juwap:"},
    "ug": {"uz": "uyg'ur", "en": "uyghur", "ru": ["по-уйгурски", "на уйгурском"], "native": ["ئۇيغۇرچە"], "body": "ru",
           "intro": "كەچۈرۈڭ، ھازىر مەن ئاددىيلاشتۇرۇلغان ھالەتتە ئىشلەۋاتىمەن، بۇ تىلدا تولۇق جاۋاب بېرەلمەيمەن.", "label": "تۆۋەندە رۇسچە جاۋاب:"},
    "tr": {"uz": "turk", "en": "turkish", "ru": ["по-турецки", "на турецком"], "native": ["türkçe"], "body": "en",
           "intro": "Üzgünüm, şu anda basit modda çalışıyorum ve bu dilde tam yanıt veremiyorum.", "label": "Aşağıda İngilizce yanıt:"},
    "zh": {"uz": "xitoy", "en": "chinese", "ru": ["по-китайски", "на китайском"], "native": ["中文", "用中文", "汉语", "漢語"], "body": "en",
           "intro": "抱歉，我目前处于简易模式，无法用该语言完整回答。", "label": "以下是英文回答："},
    "ar": {"uz": "arab", "en": "arabic", "ru": ["по-арабски", "на арабском"], "native": ["العربية", "بالعربية"], "body": "en",
           "intro": "عذرًا، أعمل حاليًا في وضع مبسّط ولا أستطيع الرد بهذه اللغة بشكل كامل.", "label": "فيما يلي الإجابة بالإنجليزية:"},
    "fa": {"uz": "fors", "en": "persian", "ru": ["по-персидски", "на персидском", "на фарси"], "native": ["فارسی", "به فارسی"], "body": "en",
           "intro": "ببخشید، اکنون در حالت ساده کار می‌کنم و نمی‌توانم به‌طور کامل به این زبان پاسخ دهم.", "label": "پاسخ به انگلیسی در ادامه آمده است:"},
    "de": {"uz": "nemis", "en": "german", "ru": ["по-немецки", "на немецком"], "native": ["deutsch", "auf deutsch"], "body": "en",
           "intro": "Entschuldigung, ich arbeite gerade im einfachen Modus und kann nicht vollständig in dieser Sprache antworten.", "label": "Hier die Antwort auf Englisch:"},
    "fr": {"uz": "fransuz", "en": "french", "ru": ["по-французски", "на французском"], "native": ["français", "en français", "francais"], "body": "en",
           "intro": "Désolé, je fonctionne actuellement en mode simplifié et ne peux pas répondre complètement dans cette langue.", "label": "Voici la réponse en anglais :"},
    "es": {"uz": "ispan", "en": "spanish", "ru": ["по-испански", "на испанском"], "native": ["español", "en español", "espanol"], "body": "en",
           "intro": "Lo siento, ahora mismo funciono en modo simplificado y no puedo responder por completo en este idioma.", "label": "Aquí tienes la respuesta en inglés:"},
    "ko": {"uz": "koreys", "en": "korean", "ru": ["по-корейски", "на корейском"], "native": ["한국어", "한국어로"], "body": "en",
           "intro": "죄송합니다. 현재 간편 모드로 작동 중이라 이 언어로 완전한 답변을 드릴 수 없습니다.", "label": "아래는 영어 답변입니다:"},
    "ja": {"uz": "yapon", "en": "japanese", "ru": ["по-японски", "на японском"], "native": ["日本語", "日本語で"], "body": "en",
           "intro": "申し訳ありません。現在は簡易モードのため、この言語で完全にお答えできません。", "label": "以下は英語での回答です："},
    "hi": {"uz": "hind", "en": "hindi", "ru": ["на хинди"], "native": ["हिन्दी", "हिंदी"], "body": "en",
           "intro": "क्षमा करें, मैं अभी सरल मोड में काम कर रहा हूँ और इस भाषा में पूरा उत्तर नहीं दे सकता।", "label": "नीचे अंग्रेज़ी में उत्तर है:"},
}

# Til almashtirish buyrug'idagi tilning nomlari (o'zbek, ingliz, rus, o'z tilida). Apostroflar solishtirishda tashlab yuboriladi.
LANG_NAMES = {
    "ru": ["rus tilida", "rus tiliga", "ruscha", "russian", "по-русски", "на русском", "русском", "русский"],
    "en": ["ingliz tilida", "ingliz tiliga", "inglizcha", "english", "in english", "по-английски", "на английском", "английском", "английский"],
    "uz": ["o'zbek tilida", "o'zbek tiliga", "o'zbekcha", "uzbek tilida", "uzbekcha", "uzbek", "по-узбекски", "на узбекском", "узбекском", "узбекский"],
}
for _code, _x in EXTRA_LANGS.items():
    LANG_NAMES[_code] = ([f"{_x['uz']} tilida", f"{_x['uz']} tiliga", f"{_x['uz']}cha", _x["en"], f"in {_x['en']}"]
                         + _x["ru"] + _x["native"])
LANG_NAMES_FLAT = {code: sorted({n.replace("'", "") for n in names}, key=len, reverse=True) for code, names in LANG_NAMES.items()}

LANG_VERBS = {"javob", "ber", "bering", "berin", "gapir", "gapiring", "yoz", "yozing", "tushuntir", "tushuntiring", "answer", "reply",
              "respond", "speak", "write", "in", "please", "pls", "plz", "iltimos", "endi", "menga", "buni", "now", "me", "to", "ответь",
              "отвечай", "ответьте", "говори", "пиши", "напиши", "пожалуйста", "теперь", "мне", "давай", "tilida", "tilga", "til", "tili",
              "gapira", "yoza", "olasanmi", "olasizmi", "mumkinmi", "bo'ladimi", "boladimi", "can", "you", "could", "talk", "switch",
              "переключись", "можешь", "ответить", "на", "по"}


def lang_command(text: str) -> Optional[str]:
    """Xabar til almashtirish buyrug'i bo'lsa tilning kodi ('ru', 'kk', 'zh' ...), aks holda None."""
    t = normalize(text).replace("'", "").strip(" .!?,")
    for lang, names in LANG_NAMES_FLAT.items():
        for name in names:
            if name in t:
                rest = re.findall(r"[\w\-]+", t.replace(name, " "))
                if all(w in LANG_VERBS for w in rest):
                    return lang
    return None


def detect_script_lang(text: str) -> Optional[str]:
    """Yozuv turiga qarab til (xitoy/yapon/koreys/arab/hind). Lotin va kirill — detect_lang."""
    kinds = set()
    for c in text:
        o = ord(c)
        if 0x3040 <= o <= 0x30FF: kinds.add("ja")
        elif 0xAC00 <= o <= 0xD7AF: kinds.add("ko")
        elif 0x4E00 <= o <= 0x9FFF: kinds.add("zh")
        elif 0x0600 <= o <= 0x06FF: kinds.add("ar")
        elif 0x0900 <= o <= 0x097F: kinds.add("hi")
    for k in ("ja", "ko", "zh", "ar", "hi"):          # yapon matnida ham ieroglif bor: kana bo'lsa — yapon
        if k in kinds:
            return k
    return None


def session_lang(history: Optional[List[dict]], question: str) -> str:
    """
    Javob tili: savol boshqa yozuvda (xitoy, arab...) yoki aniq rus/ingliz tilida bo'lsa — shu til; aks holda mehmon
    avval so'ragan til ("rus tilida javob ber" degan bo'lsa, keyingi savollarga ham shu tilda); u ham yo'q bo'lsa — o'zbek.
    """
    script = detect_script_lang(question)
    if script:
        return script
    own = detect_lang(question)
    if own != "uz":
        return own
    for m in reversed(history or []):
        if m.get("role") == "user":
            cmd = lang_command(m.get("content", ""))
            if cmd:
                return cmd
    return "uz"


LANG_SWITCHED = {
    "uz": "Xo'p, endi o'zbek tilida javob beraman. Qanday yordam bera olaman?",
    "ru": "Хорошо, дальше отвечаю по-русски. Чем могу помочь?",
    "en": "Sure, I'll answer in English from now on. How can I help?",
}


def L(uz: str, ru: Optional[str] = None, en: Optional[str] = None) -> Dict[str, Optional[str]]:
    return {"uz": uz, "ru": ru, "en": en}


def policy(title_start: str) -> str:
    return next((p["text"] for p in hotel_info.POLICIES if p["title"].startswith(title_start)), "")


def money(n) -> str:
    return f"{n}$"


