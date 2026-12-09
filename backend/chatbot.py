"""
chatbot.py — suhbat modulining INTERFEYSI.

Nega kerak? AI kaliti yo'q, AI limitga urilgan yoki internet uzilgan bo'lsa ham mehmon "yordamchi"dan foydali javob olishi kerak.
Suhbat mexanizmining o'zi suhbat/ papkasida (8 ta kichik modul). Boshqa fayllar (ai.py, routerlar/yordamchi_ai.py,
testlar) faqat SHU fayl orqali murojaat qiladi — ichki tuzilish o'zgarsa ham, ular o'zgarmaydi.

Tashqariga ochiq funksiyalar va ma'lumotlar:
  reply(savol, tarix, xonalar)      — savolga javob va keyingi savol takliflari
  exact_total(savol, tarix, xonalar) — jami narx savoliga kod hisoblagan aniq javob (yoki None)
  suggestions_for(savol, ...)       — faqat keyingi savol takliflari (AI javob berganda)
  photo_images(savol, xonalar)      — chat javobiga qo'shiladigan suratlar
  location_card(savol)              — manzil so'ralsa: xarita va "yo'l ko'rsatish" havolalari
  contains_personal_data(matn)      — pasport/karta raqami yozilganmi
  has_word(matn, so'zlar)           — kalit so'z so'z boshidan uchraydimi
  lang_command(matn)                — "rus tilida javob ber" kabi buyruqdan til kodi
  EXTRA_LANGS, LANG_NAMES           — qo'llab-quvvatlanadigan qo'shimcha tillar
"""
from suhbat.javob import exact_total, reply, suggestions_for
from suhbat.joylashuv import location_card
from suhbat.matn import has_word
from suhbat.rasmlar import photo_images
from suhbat.tahlil import contains_personal_data
from suhbat.tillar import EXTRA_LANGS, LANG_NAMES, lang_command

__all__ = ["reply", "exact_total", "suggestions_for", "photo_images", "location_card", "contains_personal_data", "has_word",
           "lang_command", "EXTRA_LANGS", "LANG_NAMES"]
