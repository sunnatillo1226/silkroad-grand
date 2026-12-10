"""
schemas.py — API orqali kiradigan va chiqadigan ma'lumotlar shakli (Pydantic).
Foydalanuvchi noto'g'ri ma'lumot yuborsa, FastAPI avtomatik xato qaytaradi.
"""
import re
from datetime import date, datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationInfo, field_validator, model_validator


class RoomOut(BaseModel):
    id: int
    code: str = ""
    name: str
    room_type: str
    price_per_night: int
    capacity: int
    included_guests: int = 0           # narxga kiritilgan mehmonlar; ortig'i qo'shimcha karavotda
    extra_bed_price: int = 0           # qo'shimcha karavot narxi ($/kecha), bo'lmasa 0
    quantity: int = 1
    size_m2: int = 0
    bed_type: str = ""
    view: str = ""
    floor: int
    floors: str = ""
    suited_for: List[str] = []
    amenities: List[str]
    description: str
    image_url: str
    images: List[dict] = []            # [{src, caption}] — xonaning ko'p suratlari
    avg_rating: Optional[float] = None
    review_count: int = 0
    available: Optional[bool] = None   # sana berilganda to'ldiriladi
    remaining: Optional[int] = None    # sana berilganda: shu sanalarda nechta xona qolgan


DOC_TYPES = ("passport", "id_card", "foreign_passport")     # pasport, ID-karta, xalqaro pasport

# Hujjat raqami formati (bo'sh joy va tire olib tashlanib, katta harfga o'tkazilgandan keyin tekshiriladi).
# Frontend (frontend/js/xona.js dagi HUJJAT_QOIDASI) ham xuddi shu qoidalarni ishlatadi — ikkalasi bir xil bo'lishi kerak.
DOC_RULES = {
    "passport": (r"[A-Z]{2}\d{7}",
                 "Pasport raqami 2 ta harf va 7 ta raqamdan iborat bo'lishi kerak. Masalan: AB1234567"),
    "id_card": (r"[A-Z]{2}\d{7}|\d{9}",
                "ID-karta raqami 2 ta harf + 7 ta raqam (AA1234567) yoki 9 ta raqamdan iborat bo'lishi kerak"),
    "foreign_passport": (r"(?=.*\d)[A-Z0-9]{6,9}",
                         "Xalqaro pasport raqami 6–9 ta harf yoki raqamdan iborat bo'lib, kamida bitta raqam bo'lishi kerak"),
}
# Nikoh guvohnomasi: seriya va raqam (harf, raqam, bo'sh joy, tire), 5–30 belgi, kamida 5 ta raqam. Masalan: I-TN 1234567
CERT_RE = r"(?=(?:\D*\d){5})[A-Za-z0-9\u0400-\u04FF \-]{5,30}"
CERT_MESSAGE = "Nikoh guvohnomasi seriyasi va raqamini to'g'ri yozing (kamida 5 ta raqam). Masalan: I-TN 1234567"
PHONE_MESSAGE = ("Telefon raqami noto'g'ri. Faqat raqam, bo'sh joy, tire, qavs va boshida + bo'lishi mumkin "
                 "(9–15 ta raqam). Masalan: +998 90 123 45 67")


PHONE_RE = r"\+?[\d\s\-]*(\(\d{1,5}\))?[\d\s\-]*"


def clean_phone(value: str) -> str:
    """Telefon formati: faqat raqam, bo'sh joy, tire, qavs (boshida +), jami 9–15 ta raqam. Bo'sh qiymat bu yerda o'tadi — majburiyligini required_phone tekshiradi."""
    value = (value or "").strip()
    if not value:
        return ""
    digits = re.sub(r"\D", "", value)
    # qavs ham mumkin: +998 (90) 123-45-67; hamma raqami bir xil (0000000000) — haqiqiy raqam emas
    if not re.fullmatch(PHONE_RE, value) or not 9 <= len(digits) <= 15 or len(set(digits)) == 1:
        raise ValueError(PHONE_MESSAGE)
    return value


def required_phone(value: str) -> str:
    """Bron uchun telefon SHART: bo'sh bo'lmasin va to'g'ri formatda bo'lsin."""
    if not (value or "").strip():
        raise ValueError("Telefon raqami majburiy — resepshn siz bilan shu raqam orqali bog'lanadi")
    return clean_phone(value)


# Matn maydonlari boshidagi va oxiridagi bo'sh joylar olib tashlanadi, keyin uzunlik tekshiriladi:
# "   " kabi faqat bo'sh joydan iborat ism yoki sharh qabul qilinmaydi.
TOZALA = ConfigDict(str_strip_whitespace=True)


class BookingUpdate(BaseModel):
    """Bronni o'zgartirish: faqat yuborilgan maydonlar o'zgaradi (xona turi, sanalar, mehmonlar soni, ism, email, telefon)."""
    model_config = TOZALA
    room_id: Optional[int] = None
    check_in: Optional[date] = None
    check_out: Optional[date] = None
    guests: Optional[int] = Field(default=None, ge=1, le=10)
    guest_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = Field(default=None, max_length=30)

    @field_validator("guest_phone")
    @classmethod
    def check_phone(cls, value: Optional[str]) -> Optional[str]:
        return None if value is None else required_phone(value)

    def only_contacts(self) -> bool:
        """Faqat aloqa ma'lumotlari (ism, email, telefon) o'zgaryaptimi — sanalar va xonaga tegilmaydi."""
        return self.room_id is None and self.check_in is None and self.check_out is None and self.guests is None


class BookingCreate(BaseModel):
    model_config = TOZALA
    room_id: int
    guest_name: str = Field(min_length=2, max_length=100)
    guest_email: EmailStr
    guest_phone: str = Field(max_length=30)                   # SHART: resepshn mehmon bilan shu raqam orqali bog'lanadi
    check_in: date
    check_out: date
    guests: int = Field(default=1, ge=1, le=10)
    # Shaxsni tasdiqlovchi hujjat — har bir bronda SHART (asl hujjat check-in da ko'rsatiladi)
    doc_type: Literal["passport", "id_card", "foreign_passport"]
    doc_number: str = Field(min_length=5, max_length=20, pattern=r"^[A-Za-z0-9 \-]+$")
    # Er-xotin sifatida joylashsa — nikoh guvohnomasi raqami SHART (mehmonxonaning ichki qoidasi)
    is_couple: bool = False
    marriage_cert_number: Optional[str] = Field(default=None, max_length=30)

    @field_validator("guest_phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        return required_phone(value)

    @field_validator("doc_number")
    @classmethod
    def check_doc_number(cls, value: str, info: ValidationInfo) -> str:
        """Hujjat raqami tanlangan hujjat turiga mos formatda bo'lishi kerak. Saqlash uchun tozalab qaytaradi."""
        compact = re.sub(r"[\s\-]", "", value).upper()
        rule = DOC_RULES.get(info.data.get("doc_type"))      # doc_type noto'g'ri bo'lsa, uning o'z xatosi chiqadi
        if rule and not re.fullmatch(rule[0], compact):
            raise ValueError(rule[1])
        return compact

    @model_validator(mode="after")
    def check_couple(self):
        if self.is_couple:
            if self.guests < 2:
                raise ValueError("Er-xotin bo'lib joylashish uchun kamida 2 mehmon bo'lishi kerak")
            cert = (self.marriage_cert_number or "").strip()
            if not cert:
                raise ValueError("Er-xotin uchun nikoh guvohnomasi raqamini kiriting")
            if not re.fullmatch(CERT_RE, cert):
                raise ValueError(CERT_MESSAGE)
        return self


class BookingOut(BaseModel):
    id: int
    code: str
    room_id: int
    room_name: str
    guest_name: str
    guest_email: str
    guest_phone: str
    check_in: date
    check_out: date
    guests: int
    total_price: int
    status: str
    created_at: datetime
    doc_type: Optional[str] = None
    doc_number_masked: Optional[str] = None     # to'liq raqam API orqali qaytarilmaydi (maxfiylik): "••••567"
    is_couple: bool = False
    checked_in_at: Optional[datetime] = None    # resepshnda "Mehmon keldi" bosilgan vaqt
    checked_out_at: Optional[datetime] = None   # "Mehmon ketdi" bosilgan vaqt


class ReviewCreate(BaseModel):
    """Sharhni faqat shu xonada bron qilgan mehmon qoldiradi: email + bron kodi bilan (soxta sharhlarga qarshi)."""
    model_config = TOZALA
    room_id: int
    email: EmailStr
    code: str = Field(min_length=6, max_length=20)
    author: str = Field(min_length=2, max_length=100)
    rating: int = Field(ge=1, le=5)
    comment: str = Field(min_length=3, max_length=1000)


class ReviewOut(BaseModel):
    id: int
    room_id: int
    author: str
    rating: int
    comment: str
    sentiment: str
    sentiment_score: float
    created_at: datetime


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=1000)


class BookingRecover(BaseModel):
    """Bron kodini unutgan mehmon: email + bronda yozilgan hujjat raqami bilan faol bronlarini topadi."""
    email: EmailStr
    doc_number: str = Field(min_length=5, max_length=20)


class GuestNoteIn(BaseModel):
    email: str = Field(min_length=3, max_length=120)
    note: str = Field(default="", max_length=1000)


class ChatRequest(BaseModel):
    messages: List[ChatMessage] = Field(min_length=1, max_length=40)


class RecommendRequest(BaseModel):
    text: str = Field(min_length=3, max_length=500)
    check_in: Optional[date] = None
    check_out: Optional[date] = None
