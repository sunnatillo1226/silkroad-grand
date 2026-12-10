"""
suhbat/mavzular.py — MA'LUMOT moduli: savol mavzulari (intent) kalit so'zlari, tayyor javoblar va keyingi savol takliflari.
"""
from typing import Dict, List, Optional

import hotel_info
from hotel_info import HOTEL
from suhbat.tillar import L

# ---------------------------------------------------------------------------
# Mavzular (intent) va ularning javoblari
# ---------------------------------------------------------------------------
# kalit so'zlar: o'zbek / rus / ingliz bir ro'yxatda. Uzunroq ibora — ko'proq ball.
INTENTS: Dict[str, List[str]] = {
    "greeting": ["salom", "assalom", "hayrli", "hello", "hi", "hey", "good morning", "good evening", "привет", "здравствуйте", "добрый"],
    "thanks": ["rahmat", "raxmat", "tashakkur", "thanks", "thank you", "спасибо", "благодарю"],
    "bye": ["xayr", "yaxshi qoling", "yaxshi qolinglar", "salomat bo'ling", "ko'rishguncha", "bye", "goodbye", "see you", "до свидания", "пока"],
    "about_bot": ["sen kim", "siz kim", "kimsan", "kimsiz", "ismin", "who are you", "your name", "ты кто", "кто ты", "как тебя зовут",
                  "nima qila olasan", "nimalarga yordam", "what can you", "yordam ber", "help", "помощь", "что ты умеешь"],
    "lost_code": ["kodni unutdim", "kodimni unutdim", "kodni yo'qotdim", "kodim yo'qoldi", "kod yo'qoldi", "kodni topolmayapman", "kodni topa olmayapman",
                  "qr kod yo'qoldi", "qr-kod yo'qoldi", "qr kodni yo'qotdim", "qr-kodni yo'qotdim", "qr kodni saqlash", "qr-kodni saqlash", "bron kodini unutdim",
                  "забыл код", "потерял код", "код брони потерял", "потерял qr", "forgot my booking code", "forgot booking code", "lost my booking code", "lost booking code",
                  "lost my qr", "lost qr code", "save qr code"],
    "booking_how": ["qanday bron", "bron qilaman", "bron qilmoqchi", "bron qilish", "bron qilmoq", "buyurtma", "band qilmoqchi", "xona olmoq", "xona olaman", "joy olmoq",
                    "how to book", "how do i book", "book a room", "make a reservation", "reserve", "забронировать", "бронь", "бронирован", "как забронировать"],
    "price_all": ["narx", "narh", "kancha pul", "нарх", "necha pul", "qancha turadi", "price", "prices", "rates", "tarif", "цены", "цена", "стоимость", "сколько стоит"],
    "cheapest": ["eng kam", "minimal", "eng arzon", "arzon xona", "arzonroq", "eng past narx", "cheapest", "cheap", "budget", "самый дешев", "дешев"],
    "premium": ["eng qimmat", "eng yaxshi xona", "eng zo'r", "lyuks", "premium", "most expensive", "luxury", "самый дорог", "люкс"],
    "recommend": ["tavsiya", "qaysi xona", "qaysi biri", "mos xona", "menga xona", "xona kerak", "xona topib", "tanlab ber", "tanlashga",
                  "recommend", "suggest", "which room", "i need a room", "looking for a room", "подскажите номер", "посоветуйте", "какой номер", "нужен номер"],
    "checkin_out": ["check-in", "check in", "checkin", "check-out", "check out", "checkout", "ro'yxatdan o'tish", "kelish vaqti",
                    "qaysi vaqt", "soat nechada", "soat nechgacha", "chiqish", "kirish vaqti", "kirish soati", "vaqti qachon", "qachon kel", "qachon chiq", "nechada", "erta kirish", "kech chiqish", "kechroq", "ertaroq", "заезд", "выезд", "во сколько", "регистрац"],
    "breakfast": ["nonushta", "ovqat", "restoran", "taom", "oshxona", "kechki ovqat", "tushlik", "bar", "breakfast", "restaurant", "food", "dinner",
                  "завтрак", "ресторан", "еда", "питание"],
    "wifi": ["wifi", "wi-fi", "wi fi", "internet", "вайфай", "интернет"],
    "parking": ["parking", "parkovka", "avtoturargoh", "turargoh", "mashina", "avtomobil", "moshina", "garaj", "автостоянка", "парковка", "машин", "car park"],
    "valet": ["valet", "valyet", "mashinamni olib", "mashinani olib", "парковщик", "voller"],
    "welcome": ["kutib olish", "kutib oladi", "kutib oluvchi", "kutib olishadi", "kutib oladimi", "salomlashish", "doorman", "bellboy", "welcome service",
                "встреча", "встречают", "greeting service"],
    "staff": ["xodim", "forma", "kiyim", "uniform", "xizmatchi", "eshik oldi", "персонал", "форма", "сотрудник", "staff"],
    "fountain": ["favvora", "fontan", "fountain", "фонтан"],
    "location": ["manzil", "qayerda", "qayerga", "joylashuv", "lokatsiya", "xarita", "adres", "location", "address", "where is", "map",
                 "адрес", "где находится", "где вы", "как добраться", "yo'l", "metro", "метро"],
    "airport": ["как добраться из аэропорта", "добраться из аэропорта", "aeroport", "samolyot", "airport", "transfer", "taksi", "taxi", "аэропорт", "трансфер", "такси"],
    "floors": ["qavat", "etaj", "floor", "lift", "yulduz", "stars", "этаж", "лифт", "звезд", "xalqaro standart", "nechta qavat"],
    "family": ["oila", "oilam", "bola", "bolalar", "farzand", "beshik", "qo'shimcha karavot", "extra bed", "доп кровать", "дополнительная кровать", "child", "children", "kids", "family", "baby", "семь", "дет", "ребен"],
    "couples": ["er-xotin", "er xotin", "juftlik", "asal oyi", "xotinim", "erim", "turmush", "couple", "honeymoon", "wife", "husband", "пара", "супруг", "медовый"],
    "accessible": ["nogiron", "aravacha", "wheelchair", "accessible", "disabled", "инвалид", "коляск"],
    "documents": ["hujjat", "pasport", "passport", "nikoh", "guvohnoma", "id karta", "id-karta", "propiska", "document", "documents", "marriage",
                  "certificate", "паспорт", "документ", "свидетельств", "брак"],
    "limit": ["nechta xona bron", "nechta xona olsa", "nechta xona olish", "nechta xonani bron", "bir nechta xona", "ko'p xona", "ko'proq xona",
              "ikkita xona", "uchta xona", "to'rtta xona", "beshta xona", "guruh", "guruh uchun", "group booking", "group", "several rooms",
              "multiple rooms", "more than one room", "how many rooms can", "несколько номеров", "сколько номеров можно", "групп"],
    "cancel": ["bekor", "cancel", "qaytadimi", "qaytar", "refund", "pulni qaytar", "отмена", "отменить", "вернуть"],
    "payment": ["to'lov", "tolov", "to'lash",  "to'la", "tola", "karta", "naqd", "payment", "pay", "card", "cash", "оплат", "карт", "наличн"],
    "pets": ["hayvon", "mushuk", "kuchuk", "itim", "itimiz", "kuchugim", "mushugim", "pet", "pets", "dog", "cat", "животн", "собак", "кошк"],
    "smoking": ["chekish", "sigaret", "smoking", "smoke", "курить", "курение"],
    "gym": ["fitnes", "fitness", "sport zal", "sportzal", "sport zali", "gym", "trenajor", "trenajyor", "trenajer", "shtanga", "gantel", "yoga", "pilates",
            "mashq qil", "sauna", "spa", "спортзал", "спорт зал", "фитнес", "тренажер", "тренажёр", "сауна", "workout", "exercise"],
    "facilities": ["konferensiya", "zal", "conference", "конференц"],
    "pool": ["basseyn", "baseyn", "bassein", "hovuz", "suzish", "pool", "swimming", "бассейн"],
    "why": ["nima uchun sizni", "nega sizni", "nima uchun mehmonxonangiz", "nega aynan", "nima uchun aynan", "nega sizning", "nima uchun sizning", "sizni tanlash", "afzallik", "nimasi yaxshi", "why choose", "why your hotel", "why should", "why you", "почему вы", "почему именно", "преимущества"],
    "services": ["qanday xizmat", "xizmatlar", "xizmat turlari", "qulayliklar", "imkoniyatlar", "nimalar bor", "what services", "services", "amenities", "what do you offer", "какие услуги", "услуги", "удобства"],
    "review": ["sharh", "baho ber", "reyting", "review", "reviews", "rating", "отзыв", "оценк"],
    "view": ["balkon", "teleminora", "minora", "manzara", "ko'rinish", "view", "balcony", "tower", "балкон", "вид", "башня"],
    "contact": ["telefon", "raqam", "aloqa", "email", "pochta", "contact", "phone", "call", "связаться", "телефон", "позвонить", "kontakt"],
    "complaint": ["shikoyat", "norozi", "muammo", "yoqmadi", "complain", "complaint", "problem", "жалоб", "проблем", "не понравил"],
    "languages": ["qaysi til", "tilda", "tillar", "language", "languages", "speak", "на каком языке", "языки"],
    "business": ["biznes", "xizmat safari", "komandirovka", "business", "ish stoli", "командировк", "деловой"],
    "late_arrival": ["kech keldim", "kech kelsam", "kech kelaman", "kech yetib", "tunda kel", "kechasi kel", "tungi reys", "tunda yetib",
                     "kelsam bo'ladimi", "kelsam mumkinmi", "yetib kelsam", "kelib qolsam", "kech soat",
                     "late arrival", "arrive late", "arriving late", "arrive at night", "поздно приед", "поздно прилет", "ночью приед"],
    "discount": ["chegirma", "aksiya", "skidka", "bonus", "promo", "discount", "special offer", "акци", "скидк"],
    "is_bot": ["robotmisan", "robotmisiz", "botmisan", "botmisiz", "odammisan", "odammisiz", "insonmisiz", "are you a robot", "are you a bot",
               "are you human", "ты бот", "ты робот", "ты человек", "вы бот", "вы робот", "вы человек"],
}

def _gym_answer() -> Dict[str, str]:
    """Fitnes zallari haqidagi javob — hotel_info.FITNESS dan yig'iladi (ma'lumot bitta joyda)."""
    f = hotel_info.FITNESS
    w, m = f["zones"][0], f["zones"][1]
    return {
        "uz": (f"{f['floor']}-qavatda ayollar va erkaklar uchun ALOHIDA fitnes zallari bor, har kuni {f['hours']}, mehmonlar uchun bepul.\n"
               f"• {w['title']} ({w['area_m2']} m²): {', '.join(w['equipment'][:4]).lower()}, yoga va pilates; alohida dush va sauna, ayol murabbiy 09:00–21:00.\n"
               f"• {m['title']} ({m['area_m2']} m²): {', '.join(m['equipment'][:4]).lower()}, gantellar 2–40 kg; alohida dush va sauna, murabbiy 09:00–21:00.\n"
               "Kirish xona kalit-kartasi bilan, sochiq va suv bepul. Shaxsiy murabbiy — resepshn orqali so'rov bilan."),
        "ru": (f"На {f['floor']} этаже есть ОТДЕЛЬНЫЕ фитнес-залы для женщин ({w['area_m2']} м²) и для мужчин ({m['area_m2']} м²), "
               f"ежедневно {f['hours']}, для гостей бесплатно. В каждом — беговые дорожки, велотренажёры, силовые тренажёры, гантели, "
               "своя раздевалка, душ и сауна; в женском зале — йога и пилатес и женщина-тренер (09:00–21:00). Вход по ключ-карте номера, полотенце и вода бесплатно."),
        "en": (f"Floor {f['floor']} has SEPARATE gyms for women ({w['area_m2']} m²) and for men ({m['area_m2']} m²), open daily {f['hours']}, free for guests. "
               "Each has treadmills, exercise bikes, strength machines and dumbbells, its own changing room, shower and sauna; the women's gym also has yoga and pilates "
               "gear and a female trainer (09:00–21:00). Entry with your room key card; towels and water are free."),
    }


ANSWERS: Dict[str, Dict[str, Optional[str]]] = {
    "gym": _gym_answer(),
    "greeting": L(
        f"Assalomu alaykum! Men {HOTEL['name']} yordamchisiman. Xona tanlash, narxlar, bron qilish va xizmatlar bo'yicha yordam beraman. Nima qiziq?",
        f"Здравствуйте! Я помощник отеля {HOTEL['name']}. Помогу с выбором номера, ценами, бронированием и услугами. Чем могу помочь?",
        f"Hello! I'm the assistant of {HOTEL['name']}. I can help with rooms, prices, booking and services. What would you like to know?"),
    "thanks": L("Arzimaydi! Yana savol bo'lsa, bemalol yozing 🙂", "Пожалуйста! Если будут вопросы — пишите 🙂", "You're welcome! Ask me anything else 🙂"),
    "bye": L("Xayr! Sizni mehmonxonamizda kutib qolamiz.", "До свидания! Будем рады видеть вас в нашем отеле.", "Goodbye! We look forward to welcoming you."),
    "about_bot": L(
        "Men mehmonxonaning AI yordamchisiman. Quyidagilarga javob bera olaman: xona turlari va narxlar, sizga mos xonani tavsiya qilish, "
        "bron qilish tartibi, kerakli hujjatlar, nonushta va xizmatlar, avtoturargoh/valet, manzil va masofalar, bekor qilish shartlari. "
        "Masalan: «2 kishi, 100$ gacha xona tavsiya qiling».",
        "Я ИИ-помощник отеля. Отвечаю про номера и цены, подбор номера, порядок бронирования, документы, завтрак и услуги, парковку, адрес и условия отмены. "
        "Например: «подберите номер на 2 человек до 100$».",
        "I'm the hotel's AI assistant. I can answer about rooms and prices, recommend a room, explain how to book, required documents, breakfast and services, "
        "parking, location and cancellation. Try: “recommend a room for 2 guests up to 100$”."),
    "late_arrival": L(
        f"Resepshn 24 soat ochiq, shuning uchun kechasi ham kelishingiz mumkin. Check-in {HOTEL['check_in']} dan boshlanadi. Juda kech yetib kelsangiz, oldindan resepshnga xabar bering: {HOTEL['phone']} — xonangiz saqlab qo'yiladi.",
        f"Ресепшн работает круглосуточно, заехать можно и ночью. Заезд с {HOTEL['check_in']}. Если приедете очень поздно, предупредите ресепшн: {HOTEL['phone']} — номер сохранят.",
        f"Reception is open 24/7, so you can arrive at night. Check-in starts at {HOTEL['check_in']}. If you arrive very late, let reception know in advance: {HOTEL['phone']}."),
    "discount": L(
        "Hozircha alohida chegirma tizimi yo'q, lekin narxga nonushta, tezkor Wi-Fi, yopiq avtoturargoh va valet allaqachon kiritilgan. 6 yoshgacha bolalar mavjud karavotda bepul. Maxsus takliflar bo'yicha resepshndan so'rang: " + HOTEL['phone'] + ".",
        "Отдельной системы скидок пока нет, но в цену уже входят завтрак, быстрый Wi-Fi, парковка и валет. Дети до 6 лет — бесплатно. По особым предложениям — на ресепшн: " + HOTEL['phone'] + ".",
        "There is no separate discount system yet, but breakfast, fast Wi-Fi, covered parking and valet are already included. Children under 6 stay free. Ask reception about special offers: " + HOTEL['phone'] + "."),
    "is_bot": L(
        "Men inson emasman, sun'iy intellekt asosidagi yordamchiman. Mehmonxona ma'lumotlari bo'yicha tez javob beraman; murakkab masalalarda resepshn xodimlari yordam beradi: " + HOTEL['phone'] + ".",
        "Я не человек, а ИИ-помощник. Быстро отвечаю по данным отеля; в сложных случаях помогут сотрудники ресепшн: " + HOTEL['phone'] + ".",
        "I'm not a human — I'm an AI assistant. I answer quickly from the hotel's data; for complex matters our reception team will help: " + HOTEL['phone'] + "."),
    "pool": L("Afsuski, mehmonxonada suzish havzasi (basseyn) yo'q. 2-qavatda ayollar va erkaklar uchun alohida fitnes zallari va saunalar bor.", "К сожалению, бассейна в отеле нет. На 2 этаже есть отдельные фитнес-залы и сауны для женщин и для мужчин.",
              "Sorry, the hotel has no swimming pool. Floor 2 has separate gyms and saunas for women and for men."),
    "why": L("Bizni tanlash sabablari: markaziy joylashuv (Amir Temur xiyobonidan 270 m), qavatlar mehmon turiga ko'ra ajratilgan (oilalar alohida, tinch qavatda), 24 soat resepshn, nonushta narxga kiritilgan, bepul yopiq avtoturargoh va valet, formadagi xodimlar kutib oladi.",
             "Почему мы: центр города, этажи по типам гостей (семьи отдельно), круглосуточный ресепшн, завтрак и парковка с валетом бесплатно, встреча гостей персоналом в форме.",
             "Why us: central location, floors separated by guest type (families on their own quiet floor), 24/7 reception, breakfast included, free covered parking with valet, uniformed greeters."),
    "review": L("Sharh qoldirish uchun «Xonalar» bo'limida o'zingiz bron qilgan xonani oching — pastda «Sharh qoldirish» formasi bor. Soxta sharhlar bo'lmasligi uchun bron emaili va bron kodi so'raladi (shu telefonda bron qilgan bo'lsangiz, o'zi yoziladi). Sharhingizni AI tahlil qiladi (ijobiy/neytral/salbiy).",
                "Отзыв может оставить гость, бронировавший этот номер: откройте номер в разделе «Xonalar» и укажите email и код брони; ИИ определяет тональность.",
                "Reviews can be left by guests who booked that room: open it in the Rooms section and enter your booking email and code; our AI detects the sentiment."),
    "lost_code": L(
        "Bron kodi yoki QR-kod yo'qolsa, xavotir olmang:\n1) «Mening bronlarim» sahifasini oching — shu telefonda bron qilgan bo'lsangiz, bron ro'yxatda turadi, kodsiz ochiladi;\n"
        "2) bo'lmasa, «Bron kodini unutdingizmi?» bo'limida email va bronda yozgan hujjat raqamini kiriting — bron kodi va QR-kodi qayta chiqadi;\n"
        "3) QR-kod ostidagi «Rasm qilib saqlash» (telefon galereyasiga) va «Kalendarga qo'shish» (1 kun oldin eslatadi) tugmalari bilan saqlab qo'ying.\n"
        f"Resepshnda kod o'rniga pasport/ID ham ko'rsatsangiz bo'ladi — xodim bronni topib beradi. Yordam: {HOTEL['phone']}.",
        "Если код брони или QR-код потерян:\n1) откройте «Mening bronlarim» — если бронировали с этого устройства, бронь в списке и открывается без кода;\n"
        "2) иначе в разделе «Bron kodini unutdingizmi?» введите email и номер документа из брони — код и QR-код появятся снова;\n"
        "3) сохраните QR-код кнопками «Rasm qilib saqlash» (в галерею) и «Kalendarga qo'shish» (напоминание за день).\n"
        f"На ресепшне можно показать паспорт/ID вместо кода. Помощь: {HOTEL['phone']}.",
        "If you lost your booking code or QR code:\n1) open «Mening bronlarim» (My bookings) — bookings made on this device are listed and open without a code;\n"
        "2) otherwise use «Bron kodini unutdingizmi?» with your email and the ID number from the booking — the code and QR code appear again;\n"
        "3) keep the QR code with “Rasm qilib saqlash” (save image) and “Kalendarga qo'shish” (calendar, reminds a day before).\n"
        f"At reception you may show your passport/ID instead of the code. Help: {HOTEL['phone']}."),
    "booking_how": L(
        "Bron qilish 5 qadamda:\n1) «Xonalar» bo'limida kirish va chiqish sanasi, mehmonlar sonini tanlang;\n2) mos xonada «Batafsil» tugmasini bosing;\n"
        "3) ism, email va telefonni kiriting (telefon majburiy — resepshn siz bilan shu raqam orqali bog'lanadi);\n4) shaxsni tasdiqlovchi hujjat turi va raqamini kiriting (er-xotin bo'lsangiz «Biz er-xotinmiz» belgisini qo'yib, nikoh guvohnomasi raqamini ham yozing);\n"
        "5) «Bron qilish» ni bosing — bron kodi (masalan SR-2026-00001) beriladi. To'lov joylashish paytida.\nBron shu qurilmada saqlanadi va «Mening bronlarim» sahifasida kodsiz ochiladi. QR-kodni rasm qilib saqlash yoki kalendarga qo'shish mumkin; kod yo'qolsa — email va hujjat raqami bilan tiklanadi.",
        "Бронирование в 5 шагов:\n1) в разделе «Номера» выберите даты и число гостей;\n2) нажмите «Батафсил» у подходящего номера;\n3) введите имя, email, телефон;\n"
        "4) укажите тип и номер документа (для пары отметьте «Мы супруги» и введите номер свидетельства о браке);\n5) нажмите «Бронировать» — получите код брони. Оплата при заселении.",
        "Booking in 5 steps:\n1) in the Rooms section choose your dates and number of guests;\n2) open the room you like;\n3) enter name, email and phone;\n"
        "4) enter your ID type and number (couples tick “We are a married couple” and add the marriage certificate number);\n5) press Book — you get a booking code. You pay at check-in."),
    "checkin_out": L(
        f"Joylashish {HOTEL['check_in']} dan, chiqish {HOTEL['check_out']} gacha. Erta kirish yoki kech chiqish — mavjudligiga qarab, resepshnga so'rov bilan. Resepshn 24 soat ochiq.",
        f"Заезд с {HOTEL['check_in']}, выезд до {HOTEL['check_out']}. Ранний заезд и поздний выезд — по наличию, по запросу. Ресепшн работает круглосуточно.",
        f"Check-in is from {HOTEL['check_in']}, check-out until {HOTEL['check_out']}. Early check-in or late check-out is subject to availability. Reception is open 24/7."),
    "breakfast": L(
        "Nonushta (shved stoli) har kuni 07:00–10:30, narxga kiritilgan. Restoranda o'zbek va yevropa taomlari, lobby-bar va xonaga ovqat yetkazish (07:00–23:00) bor; bolalar menyusi ham mavjud.",
        "Завтрак (шведский стол) ежедневно 07:00–10:30, включён в цену. Есть ресторан узбекской и европейской кухни, лобби-бар и доставка в номер (07:00–23:00), детское меню.",
        "Breakfast (buffet) is served daily 07:00–10:30 and is included. We also have a restaurant with Uzbek and European dishes, a lobby bar and room service (07:00–23:00)."),
    "wifi": L("Barcha xonalar va umumiy joylarda bepul tezkor Wi-Fi bor.", "Бесплатный быстрый Wi-Fi есть во всех номерах и общих зонах.",
              "Free high-speed Wi-Fi is available in all rooms and public areas."),
    "parking": L(
        "Yopiq yer osti avtoturargoh: 60 o'rin, mehmonlar uchun BEPUL. 5 ta elektromobil quvvatlash joyi, nogironlar uchun 4 ta kengaytirilgan o'rin, video-kuzatuv; avtomobil balandligi 2,1 m gacha. Valet xizmati ham bepul.",
        "Крытая подземная парковка: 60 мест, для гостей БЕСПЛАТНО. 5 мест для зарядки электромобилей, 4 расширенных места для маломобильных гостей, видеонаблюдение. Услуга валет бесплатна.",
        "Covered underground parking: 60 spaces, FREE for guests. 5 EV charging spots, 4 wider accessible spaces, CCTV; height limit 2.1 m. Valet service is free too."),
    "valet": L(
        "Valet: mashinangizni kirish oldida qoldiring — formadagi xodim uni yer osti avtoturargohga olib boradi va so'raganingizda 3–5 daqiqada eshik oldiga olib keladi. Mehmonlar uchun bepul, raqamli kvitansiya beriladi.",
        "Валет: оставьте машину у входа — сотрудник в форме отгонит её на подземную парковку и подаст за 3–5 минут по вашей просьбе. Для гостей бесплатно.",
        "Valet: leave your car at the entrance — a uniformed attendant parks it underground and brings it back within 3–5 minutes on request. Free for guests."),
    "welcome": L(
        "Kutib olish xizmati: 1) eshik oldida doorman mashina eshigini ochadi va kirishgacha kuzatadi; 2) lobbida formadagi xodim salomlashadi, choy/suv taklif qilinadi; "
        "3) bellboy sumkalarni yuk aravachasiga oladi, valet mashinani avtoturargohga olib boradi; 4) resepshnda hujjat tekshirilib, kalit-karta beriladi; 5) bellboy sizni xonagacha kuzatadi. Suratlar saytdagi «Kutib olish» bo'limida.",
        "Встреча гостей: 1) у входа швейцар открывает дверь; 2) в лобби вас приветствуют и предлагают чай/воду; 3) бэллбой берёт багаж, валет паркует машину; 4) на ресепшн проверяют документы и выдают ключ-карту; 5) вас провожают до номера.",
        "Welcome service: 1) a doorman opens your car door; 2) staff greet you in the lobby with tea or water; 3) a bellboy takes your luggage and the valet parks your car; 4) reception checks your ID and gives your key card; 5) the bellboy escorts you to your room."),
    "staff": L(
        "Barcha xodimlar mehmonxona formasida va ismi yozilgan nishon bilan ishlaydi. Eshik oldi xizmatchisi va yuk tashuvchilar — qizil (bordo) forma, oq qo'lqop, qora bosh kiyim; valet — yashil kurtka, oltin tugma; resepshn — qora kostyum. Batafsil «Xodimlar va xizmat» bo'limida.",
        "Все сотрудники носят форму и именной бейдж. Швейцар и бэллбои — красная форма, белые перчатки; валет — зелёная куртка; ресепшн — чёрный костюм.",
        "All staff wear uniforms and name badges: doormen and bellboys wear red uniforms with white gloves, valets green jackets, reception black suits."),
    "fountain": L("Bosh kirish oldida favvorali yashil maydon bor (kechqurun yoritiladi). Undan keyin soyabonli kirish va avtomatik shisha eshiklar.",
                  "Перед главным входом — зелёная площадка с фонтаном (вечером подсвечивается).", "There is a green area with a fountain in front of the main entrance, lit up in the evening."),
    "airport": L(
        "Aeroport masofasi: {airport}. Aeroportdan transfer oldindan buyurtma bilan, 15$ (resepshnga yozing).",
        "До аэропорта: {airport}. Трансфер из аэропорта по предварительному заказу — 15$.",
        "Airport: {airport}. Airport transfer on pre-order costs 15$."),
    "floors": L(
        "Mehmonxona {stars} yulduzli, {floors_above} qavatli (+{floors_below} yer osti avtoturargoh qavati), {elevators} ta lift. Qavatlar toifalar bo'yicha ajratilgan: "
        "2 — moslashgan xonalar; 3 — faqat oilalar (Family); 4 — yakka mehmonlar (Single); 5–6 — juftliklar (Double); 7 — do'stlar (Twin); 8 — Deluxe; 9 — Suite (Junior va Prezident).",
        "Отель {stars}★, {floors_above} этажей (+{floors_below} подземных), {elevators} лифта. Этажи разделены по типам гостей: 3 — семьи, 4 — одиночные гости, 5–6 — пары, 7 — друзья (Twin), 8 — Deluxe, 9 — Suite; 2 — номера для маломобильных гостей.",
        "{stars}-star hotel, {floors_above} floors (+{floors_below} underground), {elevators} lifts. Floors are separated by guest type: 3 — families, 4 — solo guests, 5–6 — couples, 7 — friends (Twin), 8 — Deluxe, 9 — Suites; 2 — accessible rooms."),
    "family": L(
        "Oilalar uchun alohida 3-qavat ajratilgan: faqat oilaviy xonalar (4 kishigacha, 36 m², balkon), tinch, bolalar o'yin burchagi bor. "
        "6 yoshgacha bolalar mavjud karavotda BEPUL, qo'shimcha karavot 15$/kecha, bolalar beshigi bepul. Bolalar menyusi va stuli bor. "
        "Bronda ota-ona er-xotin sifatida joylashsa, nikoh guvohnomasi raqami kiritiladi; bolalar uchun tug'ilganlik guvohnomasi yoki ID ma'lumoti olinadi.",
        "Для семей выделен отдельный 3-й этаж: только семейные номера (до 4 гостей), тихо, есть детская зона. Дети до 6 лет — бесплатно на имеющейся кровати, доп. кровать 15$/ночь, детская кроватка бесплатно.",
        "Families have their own quiet 3rd floor with Family rooms (up to 4 guests). Children under 6 stay free in existing beds, an extra bed is 15$/night, and a cot is free."),
    "couples": L(
        "Juftliklar uchun 5–6-qavatlardagi standart ikki kishilik xona ({p_DBL}$), balkonli Deluxe ({p_DLX}$, king-size) yoki kichik lyuks ({p_JSU}$) mos. "
        "Er-xotin sifatida joylashish uchun NIKOH GUVOHNOMASI kerak: bronda «Biz er-xotinmiz» belgisini qo'yib, guvohnoma raqamini kiriting; joylashishda asli ko'rsatiladi.",
        "Для пар подойдут Double (5–6 этаж), Deluxe с балконом или Junior Suite. Для проживания супругов нужно свидетельство о браке: при бронировании отметьте «Мы супруги» и введите номер.",
        "For couples: Standard Double (floors 5–6), Deluxe with balcony or Junior Suite. Married couples need a marriage certificate: tick “We are a married couple” when booking and enter its number."),
    "accessible": L(
        "2-qavatda 6 ta moslashgan xona bor: eshik 90 sm+, pandussiz kirish, aravachada kirish mumkin bo'lgan dush, tutqichlar, liftga eng yaqin. Avtoturargohda 4 ta kengaytirilgan o'rin. Bronda «Moslashgan xona» (ACC) ni tanlang.",
        "На 2 этаже 6 адаптированных номеров: двери от 90 см, без порогов, душ для коляски, поручни, рядом с лифтом. На парковке 4 расширенных места.",
        "Our 6 accessible rooms are on floor 2: 90 cm+ doors, step-free entry, roll-in shower, grab bars, next to the lift. 4 wider parking spaces."),
    "documents": L(
        "Bron formasida shaxsni tasdiqlovchi hujjat turi (pasport / ID-karta / xalqaro pasport) va raqami majburiy; asli joylashishda ko'rsatiladi. "
        "Er-xotin sifatida joylashsangiz nikoh guvohnomasi raqami ham kerak. Do'stlar, hamkasblar va qarindoshlardan guvohnoma so'ralmaydi. "
        "Chet elliklar xalqaro pasport bilan. 18 yoshgacha bolalar kattalarsiz joylashtirilmaydi. Hujjat raqamini chatga yozmang — faqat bron formasiga.",
        "При бронировании обязательны тип и номер документа (паспорт / ID-карта / загранпаспорт); оригинал предъявляется при заселении. Для проживания как супруги нужно свидетельство о браке. Номер документа не пишите в чате — только в форме.",
        "Booking requires your ID type and number (passport / ID card / foreign passport); show the original at check-in. Couples staying together need a marriage certificate. Please don't type document numbers in chat — only in the booking form."),
    "limit": L(
        f"Bitta mehmon (bir xil email yoki hujjat raqami) bir xil sanalarga ko'pi bilan {hotel_info.BOOKING_LIMITS['same_dates']} ta xona bron qila oladi, "
        f"jami esa {hotel_info.BOOKING_LIMITS['active']} ta faol bron. Har bir xona alohida bron qilinadi va har biriga o'z bron kodi beriladi. "
        f"Ko'proq xona kerak bo'lsa (guruh, to'y, konferensiya), resepshnga murojaat qiling: {HOTEL['phone']}.",
        f"Один гость (тот же email или документ) может забронировать не более {hotel_info.BOOKING_LIMITS['same_dates']} номеров на одни даты "
        f"и не более {hotel_info.BOOKING_LIMITS['active']} активных броней. Для групп обратитесь на ресепшн: {HOTEL['phone']}.",
        f"One guest (same email or ID) can book up to {hotel_info.BOOKING_LIMITS['same_dates']} rooms for the same dates and up to "
        f"{hotel_info.BOOKING_LIMITS['active']} active bookings in total. For groups, please contact reception: {HOTEL['phone']}."),
    "cancel": L("Bronni check-in sanasidan 24 soat oldin bepul bekor qilish mumkin («Mening bronlarim» bo'limida). Undan keyin bekor qilinsa yoki kelmasangiz, ko'pi bilan 1 kecha narxi undirilishi mumkin. Joylashgandan keyin bron faqat resepshn orqali o'zgartiriladi. To'lov joylashish paytida olinadi, shuning uchun bepul bekor qilishda pul qaytarish shart emas.",
                "Бесплатная отмена — не позднее чем за 24 часа до заезда (раздел «Мои брони»). При более поздней отмене или незаезде может быть удержана стоимость 1 ночи. После заселения изменения — только через ресепшн. Оплата при заселении.",
                "Free cancellation up to 24 hours before check-in (My bookings section). For a later cancellation or a no-show, up to 1 night may be charged. After check-in, changes go through reception. You pay at check-in."),
    "payment": L("To'lov joylashish paytida bank kartasi yoki naqd pul bilan. Onlayn to'lov hozircha yo'q.", "Оплата при заселении картой или наличными. Онлайн-оплаты пока нет.",
                 "You pay at check-in by card or cash. Online payment is not available yet."),
    "pets": L("Uy hayvonlari qabul qilinmaydi (yo'lboshlovchi xizmat itlari bundan mustasno).", "Домашние животные не принимаются (кроме собак-поводырей).",
              "Pets are not accepted (guide dogs are welcome)."),
    "smoking": L("Barcha xonalar chekilmaydigan; chekish faqat belgilangan joylarda.", "Все номера для некурящих; курение — только в отведённых местах.",
                 "All rooms are non-smoking; smoking is allowed only in designated areas."),
    "services": L(
        "Asosiy xizmatlar: 24 soat resepshn; nonushta (shved stoli) narxga kiritilgan; restoran, lobby-bar va xonaga ovqat; bepul tezkor Wi-Fi; bepul yopiq avtoturargoh va valet; kutib olish xizmati (doorman, bellboy); ayollar va erkaklar uchun alohida fitnes zallari va saunalar (2-qavat); konferensiya zali (80 kishigacha) va biznes burchak; bolalar o'yin burchagi va beshik; nogironlar uchun moslashgan xonalar; aeroportdan transfer (oldindan buyurtma bilan, 15$).",
        "Основные услуги: круглосуточный ресепшн; завтрак (шведский стол) включён; ресторан, лобби-бар и еда в номер; бесплатный быстрый Wi-Fi; бесплатные крытая парковка и валет; встреча гостей (швейцар, бэллбой); отдельные фитнес-залы и сауны для женщин и мужчин (2 этаж); конференц-зал до 80 человек и бизнес-уголок; детская зона и кроватка; адаптированные номера; трансфер из аэропорта по заказу (15$).",
        "Main services: 24/7 reception; breakfast buffet included; restaurant, lobby bar and room service; free fast Wi-Fi; free covered parking and valet; welcome service (doorman, bellboy); separate gyms and saunas for women and men (floor 2); conference hall for up to 80 and a business corner; kids' play area and cots; accessible rooms; airport transfer on pre-order (15$)."),
    "facilities": L(
        "Ayollar va erkaklar uchun alohida fitnes zallari va saunalar 2-qavatda; konferensiya zali (80 kishigacha, proyektor va ovoz tizimi) 1-qavatda; biznes burchak (kompyuter, printer) ham bor. Saytdagi «Suratlar» bo'limida zallar va yashil hududlarni ko'rishingiz mumkin.",
        "Отдельные фитнес-залы и сауны для женщин и мужчин на 2 этаже, конференц-зал до 80 человек на 1 этаже, бизнес-уголок. Фото — в разделе «Suratlar».",
        "Separate gyms and saunas for women and men are on floor 2; a conference hall for up to 80 people is on floor 1; there's also a business corner. See photos in the gallery."),
    "view": L("{view}", "Номера с балконом (Deluxe, Family, Junior Suite, Prezident) выходят на северо-восток: слева — Ташкентская телебашня, справа — парк. См. раздел «Balkondan ko'rinish».",
              "Balcony rooms face north-east: the Tashkent TV Tower is on the left, the park on the right. See the balcony view section."),
    "contact": L(f"Resepshn 24 soat ishlaydi: tel. {HOTEL['phone']}, email {HOTEL['email']}. Tillar: o'zbek, rus, ingliz.",
                 f"Ресепшн круглосуточно: тел. {HOTEL['phone']}, email {HOTEL['email']}.", f"Reception is open 24/7: tel. {HOTEL['phone']}, email {HOTEL['email']}."),
    "complaint": L(f"Noqulaylik uchun uzr so'raymiz. Iltimos, muammoni resepshnga ({HOTEL['phone']}) yoki {HOTEL['email']} ga yozing — tezda hal qilamiz. Sharhni xona oynasidagi «Sharh qoldirish» orqali ham qoldirishingiz mumkin.",
                  f"Приносим извинения. Пожалуйста, сообщите на ресепшн ({HOTEL['phone']}) или на {HOTEL['email']} — мы быстро решим вопрос.",
                  f"We're sorry about that. Please tell reception ({HOTEL['phone']}) or write to {HOTEL['email']} and we'll fix it quickly."),
    "languages": L("Xodimlarimiz o'zbek, rus va ingliz tillarida xizmat ko'rsatadi. Bu yordamchi AI rejimida istalgan tilda javob beradi: o'zbek, qoraqalpoq, qozoq, qirg'iz, tojik, turkman, uyg'ur, rus, ingliz, turk, xitoy, arab, fors, nemis, fransuz, ispan, koreys, yapon, hind va boshqalar — shunchaki til nomini ayting (masalan, «qozoq tilida javob ber»). Oddiy (zaxira) rejimda to'liq javob o'zbek, rus va ingliz tillarida; boshqa tillarda qisqa izoh va rus yoki ingliz tilidagi javob beriladi.",
                   "Персонал говорит по-узбекски, по-русски и по-английски. В режиме ИИ помощник отвечает на любом языке: узбекский, каракалпакский, казахский, киргизский, таджикский, туркменский, уйгурский, русский, английский, турецкий, китайский, арабский, персидский, немецкий, французский, испанский, корейский, японский, хинди и другие — просто назовите язык. В обычном (резервном) режиме полные ответы доступны на узбекском, русском и английском.",
                   "Our staff speak Uzbek, Russian and English. In AI mode this assistant answers in any language: Uzbek, Karakalpak, Kazakh, Kyrgyz, Tajik, Turkmen, Uyghur, Russian, English, Turkish, Chinese, Arabic, Persian, German, French, Spanish, Korean, Japanese, Hindi and more. Just name the language. In basic (fallback) mode, full answers are available in Uzbek, Russian and English."),
    "business": L("Xizmat safari uchun standart yakka xona (4-qavat, {p_SGL}$) yoki Deluxe (8-qavat, {p_DLX}$) qulay: ish stoli, tezkor Wi-Fi, tinch joy. 1-qavatda konferensiya zali (80 kishi) va biznes burchak bor.",
                  "Для командировки подойдут Single ({p_SGL}$) или Deluxe ({p_DLX}$): рабочий стол, быстрый Wi-Fi. Есть конференц-зал на 80 человек и бизнес-уголок.",
                  "For business trips: Standard Single ({p_SGL}$) or Deluxe ({p_DLX}$) with a desk and fast Wi-Fi. A 80-person conference hall and business corner are available."),
}

# Javobdan keyin taklif qilinadigan keyingi savollar (tugma bo'lib chiqadi)
FOLLOW_UPS: Dict[str, Dict[str, List[str]]] = {
    "uz": {
        "greeting": ["Xona narxlari qancha?", "Qanday bron qilaman?", "Oilam uchun xona kerak"],
        "price_all": ["Eng arzon xona qaysi?", "Nonushta narxga kiradimi?", "Qanday bron qilaman?"],
        "cheapest": ["Standart yakka xona haqida", "Qanday bron qilaman?", "Avtoturargoh bormi?"],
        "premium": ["Prezident lyuksi haqida", "Balkondan nima ko'rinadi?", "Qanday bron qilaman?"],
        "recommend": ["Qanday bron qilaman?", "Nonushta bormi?", "Qanday hujjatlar kerak?"],
        "booking_how": ["Qanday hujjatlar kerak?", "Bekor qilish shartlari?", "To'lov qanday?"],
        "lost_code": ["Bronni qanday bekor qilaman?", "Check-in vaqti?", "Qanday hujjatlar kerak?"],
        "checkin_out": ["Nonushta bormi?", "Avtoturargoh bormi?", "Kutib olish xizmati qanday?"],
        "breakfast": ["Wi-Fi bormi?", "Check-in vaqti?", "Xona narxlari qancha?"],
        "parking": ["Valet xizmati qanday?", "Manzil qayerda?", "Kutib olish xizmati qanday?"],
        "valet": ["Avtoturargoh bormi?", "Kutib olish xizmati qanday?", "Xodimlar qanday formada?"],
        "welcome": ["Valet xizmati qanday?", "Check-in vaqti?", "Qanday hujjatlar kerak?"],
        "location": ["Aeroportdan qanday boraman?", "Balkondan nima ko'rinadi?", "Avtoturargoh bormi?"],
        "airport": ["Manzil qayerda?", "Check-in vaqti?", "Qanday bron qilaman?"],
        "documents": ["Er-xotinlar uchun nima kerak?", "Qanday bron qilaman?", "Bekor qilish shartlari?"],
        "couples": ["Deluxe (hashamatli) xona haqida", "Qanday hujjatlar kerak?", "Qanday bron qilaman?"],
        "family": ["Oilaviy xona haqida", "Oilalar qaysi qavatda?", "Nonushta bormi?"],
        "floors": ["Oilalar qaysi qavatda?", "Nogironlar uchun xona bormi?", "Balkondan nima ko'rinadi?"],
        "cancel": ["To'lov qanday?", "Qanday bron qilaman?", "Check-in vaqti?"],
        "limit": ["Qanday bron qilaman?", "Bekor qilish shartlari?", "Konferensiya zali bormi?"],
        "pool": ["Fitnes zal bormi?", "Nonushta bormi?", "Xona narxlari qancha?"],
        "why": ["Xona narxlari qancha?", "Oilalar qaysi qavatda?", "Qanday bron qilaman?"],
        "services": ["Nonushta bormi?", "Fitnes zal bormi?", "Xona narxlari qancha?"],
        "review": ["Xona narxlari qancha?", "Qanday bron qilaman?", "Manzil qayerda?"],
        "view": ["Deluxe (hashamatli) xona haqida", "Manzil qayerda?", "Qanday bron qilaman?"],
        "room": ["Qanday bron qilaman?", "Nonushta bormi?", "Xona narxlari qancha?"],
        "photos": ["Hammom suratlari", "Balkon suratlari", "Xona narxlari qancha?"],
        "default": ["Xona narxlari qancha?", "Qanday bron qilaman?", "Avtoturargoh bormi?"],
    },
    "ru": {"default": ["Сколько стоят номера?", "Как забронировать?", "Есть ли парковка?"]},
    "en": {"default": ["How much are the rooms?", "How do I book?", "Is there parking?"]},
}

NON_HOTEL_WORDS = ["bitkoin", "bitcoin", "kripto", "crypto", "ethereum", "efirium", "dollar kurs", "valyuta kurs", "kurs valyut", "oltin narx",
                   "gold price", "neft", "benzin", "propan", "gaz narx", "биткоин", "крипто", "курс доллар", "курс валют", "цена золота", "бензин",
                   "kredit", "qarz", "ssuda", "ipoteka", "loan", "mortgage", "кредит", "ипотек", "займ"]

OFF_TOPIC_NOTE = {
    "uz": ("Bu savol mehmonxona xizmatlariga tegishli emas ko'rinadi, shuning uchun aniq javob bera olmayman. "
           "Men xonalar va narxlar, bron qilish, hujjatlar, nonushta, avtoturargoh, manzil va boshqa xizmatlar bo'yicha yordam beraman. "
           f"Boshqa savol bo'lsa, resepshn: {HOTEL['phone']} (24 soat)."),
    "ru": ("Не уверен, что смогу точно ответить на этот вопрос. Я помогаю с номерами и ценами, бронированием, документами, завтраком, парковкой, адресом и услугами. "
           f"Остальное — на ресепшн: {HOTEL['phone']} (круглосуточно)."),
    "en": ("I'm not sure I can answer that accurately. I can help with rooms and prices, booking, documents, breakfast, parking, location and services. "
           f"For anything else, call reception: {HOTEL['phone']} (24/7)."),
}
LANG_NOTE = {
    "ru": "Подробный ответ пока доступен на узбекском языке:\n",
    "en": "A detailed answer is currently available in Uzbek:\n",
}


