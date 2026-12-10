"""
test_api.py — asosiy funksiyalarni avtomatik tekshiradi.
Ishga tushirish (backend papkasida):   pytest -v
"""
from datetime import date, datetime, timedelta, timezone

import sozlamalar

ADMIN = {"X-Admin-Key": "test-key"}


def d(days):
    """Bugundan (Toshkent sanasi, server bilan bir xil) `days` kun keyingi sana (matn ko'rinishida)."""
    return str(sozlamalar.bugun() + timedelta(days=days))


def rid(client, code):
    """Xona turining id sini kodi (SGL, DBL, DLX, FAM, PRS ...) bo'yicha topadi."""
    return next(r["id"] for r in client.get("/api/rooms").json() if r["code"] == code)


def book(client, room="DLX", start=10, end=12, guests=2, email="ali@mail.com", **extra):
    """room — xona kodi (matn) yoki id (son). Hujjat bron uchun shart, shuning uchun sukut bo'yicha qo'shiladi."""
    room_id = rid(client, room) if isinstance(room, str) else room
    body = {"room_id": room_id, "guest_name": "Ali Valiyev", "guest_email": email,
            "check_in": d(start), "check_out": d(end), "guests": guests,
            "doc_type": "passport", "doc_number": "AB1234567", "guest_phone": "+998 90 111 22 33"}
    body.update(extra)
    return client.post("/api/bookings", json=body)


# ---------------- Xonalar ----------------
def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"
    assert r.json()["ai_enabled"] is False          # testda token yo'q -> zaxira rejim


def test_rooms_list_sorted_by_price(client):
    rooms = client.get("/api/rooms").json()
    assert len(rooms) == 8                       # 8 xona turi (jami 84 xona)
    prices = [x["price_per_night"] for x in rooms]
    assert prices == sorted(prices)


def test_rooms_filter_by_guests(client):
    rooms = client.get("/api/rooms?guests=4").json()
    assert rooms and all(x["capacity"] >= 4 for x in rooms)


def test_rooms_have_rating_from_seed_reviews(client):
    room = client.get(f"/api/rooms/{rid(client, 'DLX')}").json()
    assert room["review_count"] == 1 and room["avg_rating"] == 5.0


def test_unknown_room_404(client):
    assert client.get("/api/rooms/999").status_code == 404


# ---------------- Bron qilish ----------------
def test_booking_success_and_price(client):
    r = book(client, "DLX", start=10, end=13)         # Deluxe 95$ x 3 kecha
    assert r.status_code == 200
    body = r.json()
    assert body["total_price"] == 285
    assert body["code"].startswith("SR-") and body["status"] == "confirmed"


def test_quantity_limits_overlapping_bookings(client):
    """Prezident Suite'dan 2 ta bor: ikkita bron o'tadi, uchinchisi (sanasi kesishsa) rad etiladi."""
    assert book(client, "PRS", start=10, end=14, guests=2, email="a@mail.com").status_code == 200
    assert book(client, "PRS", start=12, end=15, guests=2, email="b@mail.com").status_code == 200
    assert book(client, "PRS", start=13, end=14, guests=2, email="c@mail.com").status_code == 409
    assert book(client, "PRS", start=20, end=22, guests=2, email="c@mail.com").status_code == 200   # boshqa sana


def test_back_to_back_booking_allowed(client):
    """Bir mehmon 14-kuni chiqadi, ikkinchisi 14-kuni kiradi — bu ruxsat etilishi kerak (PRS: 2 ta bor)."""
    for _ in range(2):
        assert book(client, "PRS", start=10, end=14).status_code == 200
    assert book(client, "PRS", start=14, end=16, email="boshqa@mail.com").status_code == 200


def test_remaining_and_availability_flag(client):
    book(client, "PRS", start=10, end=12)
    rooms = {x["code"]: x for x in client.get(f"/api/rooms?check_in={d(10)}&check_out={d(12)}").json()}
    assert rooms["PRS"]["remaining"] == 1 and rooms["PRS"]["available"] is True
    book(client, "PRS", start=10, end=12, email="b@mail.com")
    rooms = {x["code"]: x for x in client.get(f"/api/rooms?check_in={d(10)}&check_out={d(12)}").json()}
    assert rooms["PRS"]["available"] is False and rooms["PRS"]["remaining"] == 0
    assert rooms["SGL"]["available"] is True and rooms["SGL"]["remaining"] == 12
    # faqat bo'shlarini so'rasak PRS ro'yxatda bo'lmaydi
    only = client.get(f"/api/rooms?check_in={d(10)}&check_out={d(12)}&only_available=true").json()
    assert all(x["code"] != "PRS" for x in only)


def test_suited_for_filter(client):
    fam = {x["code"] for x in client.get("/api/rooms?suited_for=family").json()}
    assert "FAM" in fam and "SGL" not in fam
    acc = client.get("/api/rooms?suited_for=accessible").json()
    assert any(x["code"] == "ACC" for x in acc)


def test_hotel_profile(client):
    h = client.get("/api/hotel").json()
    assert h["rooms_total"] == 84 and h["room_types"] == 8 and h["stars"] == 4
    assert h["check_in"] == "14:00" and h["floors_above"] == 9
    assert any("Avtoturargoh" in g["group"] for g in h["facilities"])
    titles = [c["title"] for c in h["documents"]["cards"]]
    assert any("Er-xotin" in t for t in titles) and any("Oilalar" in t for t in titles)
    assert len(h["audiences"]) == 7 and h["photo_credits"]


def test_hotel_building_staff_and_floors(client):
    """Bino rasmi va xodimlar bo'limi uchun ma'lumot: qavatlar, favvora/valet, forma."""
    h = client.get("/api/hotel").json()
    floors = {f["floor"]: f for f in h["floors"]}
    assert set(floors) == {9, 8, 7, 6, 5, 4, 3, 2, 1, -1, -2}
    assert sorted(r["code"] for r in floors[9]["room_types"]) == ["JSU", "PRS"]   # eng yuqori qavat — suite qavati
    assert floors[1]["room_types"] == [] and "resepshn" in floors[1]["what"].lower()
    assert "favvora" in h["entrance"]["fountain"].lower() and "valet" in h["entrance"]["valet"].lower()
    roles = " ".join(p["role"] for p in h["staff"])
    assert "Valet" in roles and "Eshik oldi" in roles and all(p["uniform"] and p["colors"] for p in h["staff"])


def test_ai_chat_valet_and_fountain(client):
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    assert "olib keladi" in ask("Valet xizmati qanday?")
    assert "favvora" in ask("Mehmonxona oldida favvora bormi?").lower()


def test_booking_validation(client):
    assert book(client, start=-3, end=-1).status_code == 400            # o'tgan sana
    assert book(client, start=10, end=10).status_code == 400            # 0 kecha
    assert book(client, "SGL", guests=2).status_code == 400             # sig'maydi (Single: 1 kishi)
    assert book(client, start=10, end=45).status_code == 400            # 30 kechadan ko'p
    assert book(client, start=400, end=402).status_code == 400          # 1 yildan uzoq
    assert book(client, 999).status_code == 404                 # xona yo'q
    assert book(client, email="notanemail").status_code == 422          # email noto'g'ri


def test_booking_requires_identity_document(client):
    """Shaxsni tasdiqlovchi hujjat turi va raqamisiz bron qilib bo'lmaydi."""
    room_id = rid(client, "DLX")
    base = {"room_id": room_id, "guest_name": "Ali Valiyev", "guest_email": "ali@mail.com",
            "check_in": d(10), "check_out": d(12), "guests": 2, "guest_phone": "+998 90 111 22 33"}
    assert client.post("/api/bookings", json=base).status_code == 422                                   # hujjat yo'q
    assert client.post("/api/bookings", json={**base, "doc_type": "passport", "doc_number": "12"}).status_code == 422   # juda qisqa
    assert client.post("/api/bookings", json={**base, "doc_type": "library_card", "doc_number": "AB1234567"}).status_code == 422
    ok = client.post("/api/bookings", json={**base, "doc_type": "id_card", "doc_number": "AA 7654321"})
    assert ok.status_code == 200
    body = ok.json()
    assert body["doc_type"] == "id_card" and body["doc_number_masked"].endswith("321")
    assert "7654321" not in str(body)                       # to'liq raqam API javobida chiqmaydi


def test_document_number_format_by_type(client):
    """Hujjat raqami tanlangan turga mos bo'lishi kerak: "etmiman" kabi matn bilan bron o'tmaydi."""
    for bad in ("etmiman", "ABCDEFGHI", "1234567", "A1234567", "AB12345678"):
        r = book(client, doc_type="passport", doc_number=bad)
        assert r.status_code == 422, bad
        assert "Pasport raqami" in r.text                   # foydalanuvchiga tushunarli xabar
    assert book(client, doc_type="id_card", doc_number="etmiman").status_code == 422
    assert book(client, doc_type="foreign_passport", doc_number="etmiman").status_code == 422      # raqam yo'q
    # to'g'ri formatlar (harf kattaligi, bo'sh joy va tire e'tiborga olinmaydi)
    assert book(client, "DLX", start=10, end=11, doc_type="passport", doc_number="ab 1234567").status_code == 200
    assert book(client, "DLX", start=12, end=13, doc_type="id_card", doc_number="123456789").status_code == 200
    assert book(client, "DLX", start=14, end=15, doc_type="id_card", doc_number="AA-7654321").status_code == 200
    assert book(client, "DLX", start=16, end=17, doc_type="foreign_passport", doc_number="X1234567").status_code == 200


def test_phone_number_format(client):
    """Telefon SHART va to'g'ri bo'lishi kerak ("+998yettiyuzqiriqshiliqpiliq" o'tmaydi)."""
    for bad in ("+998yettiyuzqiriqshiliqpiliq", "abcdefghij", "12345", "+998 90 123", "998+901234567", "+1234567890123456"):
        r = book(client, guest_phone=bad)
        assert r.status_code == 422, bad
        assert "Telefon raqami" in r.text
    for empty in ("", "   "):
        r = book(client, "DLX", start=10, end=11, guest_phone=empty)                                   # bo'sh — mumkin emas
        assert r.status_code == 422 and "majburiy" in r.text
    body = {"room_id": rid(client, "DLX"), "guest_name": "Ali Valiyev", "guest_email": "ali@mail.com", "check_in": d(10),
            "check_out": d(11), "guests": 1, "doc_type": "passport", "doc_number": "AB1234567"}
    assert client.post("/api/bookings", json=body).status_code == 422                                  # maydon umuman yo'q
    assert book(client, "DLX", start=12, end=13, guest_phone="+998 90 123 45 67").status_code == 200
    assert book(client, "DLX", start=14, end=15, guest_phone="90-123-45-67").status_code == 200


def test_couple_needs_marriage_certificate(client):
    """Er-xotin sifatida joylashish uchun nikoh guvohnomasi raqami shart; do'stlar uchun shart emas."""
    assert book(client, "DBL", is_couple=True).status_code == 422                                      # guvohnoma yo'q
    assert book(client, "DBL", is_couple=True, marriage_cert_number="  ").status_code == 422
    assert book(client, "SGL", guests=1, is_couple=True, marriage_cert_number="I-TN 123456").status_code in (400, 422)   # 1 mehmon er-xotin bo'lolmaydi
    ok = book(client, "DBL", is_couple=True, marriage_cert_number="I-TN 123456")
    assert ok.status_code == 200 and ok.json()["is_couple"] is True
    friends = book(client, "TWN", email="d@mail.com")                                                  # er-xotin emas -> guvohnoma kerak emas
    assert friends.status_code == 200 and friends.json()["is_couple"] is False


def test_cancel_frees_room_and_checks_owner(client):
    booking = book(client, start=10, end=12).json()
    url = f"/api/bookings/{booking['id']}/cancel"
    assert client.post(f"{url}?email=x@mail.com&code={booking['code']}").status_code == 404         # begona email
    assert client.post(f"{url}?email=ali@mail.com&code=SR-2026-99999").status_code == 404           # noto'g'ri kod
    assert client.post(f"{url}?email=ali@mail.com").status_code == 422                              # kodsiz mumkin emas
    assert client.post(f"{url}?email=ali@mail.com&code={booking['code']}").status_code == 200
    assert client.post(f"{url}?email=ali@mail.com&code={booking['code']}").status_code == 400       # ikki marta emas
    assert book(client, start=10, end=12, email="boshqa@mail.com").status_code == 200   # xona bo'shadi


def test_my_bookings_email_is_case_insensitive(client):
    code = book(client, email="Ali@Mail.com").json()["code"]
    items = client.get(f"/api/bookings?email=ALI@mail.com&code={code.lower()}").json()           # katta-kichik harf farqi yo'q
    assert len(items) == 1 and items[0]["room_name"].startswith("Deluxe")


def test_my_bookings_need_email_and_booking_code(client):
    """Faqat email bilan birovning bronini (ism, telefon) ko'rib bo'lmaydi: email VA bron kodi birga kerak."""
    mine = book(client, "DLX", start=10, end=12, email="ali@mail.com", guest_phone="+998 90 123 45 67").json()
    other = book(client, "DBL", start=10, end=12, email="vali@mail.com").json()
    assert client.get("/api/bookings?email=ali@mail.com").status_code == 422                      # kodsiz — rad
    assert client.get(f"/api/bookings?email=vali@mail.com&code={mine['code']}").json() == []      # boshqa emailga o'z kodi — bo'sh
    assert client.get(f"/api/bookings?email=ali@mail.com&code={other['code']}").json() == []      # boshqaning kodi — bo'sh
    assert client.get("/api/bookings?email=ali@mail.com&code=bu-kod-emas").json() == []           # noto'g'ri shakl — bo'sh
    ok = client.get(f"/api/bookings?email=ali@mail.com&code={mine['code']}").json()
    assert len(ok) == 1 and ok[0]["code"] == mine["code"] and ok[0]["guest_phone"] == "+998 90 123 45 67"
    # begona odam birovning bronini bekor qila olmaydi (hatto tartib raqamini taxmin qilsa ham)
    assert client.post(f"/api/bookings/{other['id']}/cancel?email=ali@mail.com&code={mine['code']}").status_code == 404
    assert client.get(f"/api/bookings?email=vali@mail.com&code={other['code']}").json()[0]["status"] == "confirmed"


# ---------------- Sharhlar (AI sentiment, zaxira rejim) ----------------
def _sharh_uchun_bron(client, room="SGL", email="sharh@mail.com"):
    """Sharh yozish uchun shu xonada bron kerak: email + bron kodi qaytariladi."""
    r = book(client, room, 10, 11, guests=1, email=email)
    assert r.status_code == 200, r.text
    return {"email": email, "code": r.json()["code"]}


def test_review_sentiment(client):
    good = client.post("/api/reviews", json={"room_id": rid(client, "SGL"), "author": "Ali", "rating": 5,
                                              "comment": "Juda toza va qulay, rahmat!", **_sharh_uchun_bron(client)}).json()
    bad = client.post("/api/reviews", json={"room_id": rid(client, "SGL"), "author": "Vali", "rating": 1,
                                             "comment": "Iflos va shovqin, yomon xizmat",
                                             **_sharh_uchun_bron(client, email="vali@mail.com")}).json()
    assert good["sentiment"] == "positive" and bad["sentiment"] == "negative"


def test_review_validation(client):
    egasi = _sharh_uchun_bron(client)
    r = client.post("/api/reviews", json={"room_id": rid(client, "SGL"), "author": "Ali", "rating": 9, "comment": "yaxshi", **egasi})
    assert r.status_code == 422


def test_review_only_from_guest_who_booked_this_room(client):
    """Soxta sharhga qarshi: sharhni faqat shu xona turida bron qilgan mehmon (email + bron kodi) yoza oladi."""
    egasi = _sharh_uchun_bron(client, "SGL")
    sgl, dlx = rid(client, "SGL"), rid(client, "DLX")
    matn = {"author": "Ali", "rating": 5, "comment": "Juda yaxshi xona"}
    assert client.post("/api/reviews", json={"room_id": sgl, **matn}).status_code == 422                     # kod va emailsiz
    assert client.post("/api/reviews", json={"room_id": sgl, **matn, "email": "begona@mail.com",
                                             "code": egasi["code"]}).status_code == 403                       # begona email
    assert client.post("/api/reviews", json={"room_id": dlx, **matn, **egasi}).status_code == 403            # boshqa xona
    assert client.post("/api/reviews", json={"room_id": sgl, **matn, **egasi}).status_code == 200
    assert client.post("/api/reviews", json={"room_id": sgl, **matn, **egasi}).status_code == 409            # bitta bronga bitta sharh
    bron_id = int(egasi["code"].split("-")[-1])
    assert client.post(f"/api/bookings/{bron_id}/cancel", params=egasi).status_code == 200
    assert client.post("/api/reviews", json={"room_id": sgl, **matn, **egasi}).status_code == 403            # bekor qilingan bron


def test_today_is_tashkent_date_not_server_utc():
    """Render serveri UTC da: sana qoidalari Toshkent sanasi (UTC+5) bo'yicha bo'lishi kerak, date.today() emas."""
    assert sozlamalar.bugun() == (datetime.now(timezone.utc) + timedelta(hours=5)).date()
    from pathlib import Path
    papka = Path(sozlamalar.__file__).parent
    for fayl in ["umumiy.py", "services.py", "routerlar/mehmonxona.py", "routerlar/admin.py"]:
        assert "date.today()" not in (papka / fayl).read_text(encoding="utf-8"), fayl


# ---------------- AI ----------------
def test_ai_recommend_family_first(client):
    r = client.post("/api/ai/recommend", json={"text": "Oilam bilan 4 kishi, balkonli xona kerak, 160$ gacha"}).json()
    assert r["filters"]["guests"] == 4 and r["filters"]["max_price"] == 160
    assert r["rooms"][0]["name"] == "Oilaviy xona"
    assert all(x["capacity"] >= 4 and x["price_per_night"] <= 160 for x in r["rooms"])


def test_ai_keyword_not_matched_inside_word(client):
    """"gacha" so'zi ichidagi "ac" konditsioner deb tushunilmasligi kerak (avval shunday xato bor edi)."""
    f = client.post("/api/ai/recommend", json={"text": "100$ gacha xona kerak"}).json()["filters"]
    assert "konditsioner" not in f["amenities"]


def test_ai_recommend_skips_fully_booked_type(client):
    prs = rid(client, "PRS")
    book(client, "PRS", start=10, end=12)
    book(client, "PRS", start=10, end=12, email="b@mail.com")          # ikkala Prezident Suite band
    r = client.post("/api/ai/recommend", json={"text": "lyuks suite kerak", "check_in": d(10), "check_out": d(12)}).json()
    assert all(x["id"] != prs for x in r["rooms"])


def test_ai_detects_audience(client):
    r = client.post("/api/ai/recommend", json={"text": "turmush o'rtog'im bilan asal oyiga, balkonli xona"}).json()
    assert r["filters"]["audience"] == "couple" and "balkon" in r["filters"]["amenities"]
    assert r["rooms"] and "couple" in r["rooms"][0]["suited_for"]
    f = client.post("/api/ai/recommend", json={"text": "nogironlar uchun xona kerak"}).json()["filters"]
    assert f["audience"] == "accessible"


def test_ai_chat_documents_and_parking(client):
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    answer = ask("Er-xotin bo'lsak nikoh guvohnomasi kerakmi?").lower()
    assert "nikoh" in answer and "kerak" in answer and "pasport" in answer
    assert "BEPUL" in ask("Mashina qo'yadigan joy bormi?")


def test_ai_chat_fallback(client):
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Chiqish vaqti qachon?"}]}).json()
    assert "12:00" in r["answer"] and r["source"] == "fallback"


# ---------------- Admin va tezlik ----------------
def test_admin_requires_key(client):
    assert client.get("/api/admin/stats").status_code == 401
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "wrong"}).status_code == 401
    assert client.get("/api/admin/stats", headers=ADMIN).status_code == 200


def test_weak_admin_key_is_disabled_on_internet_server(client, monkeypatch):
    """Internetdagi serverda (PostgreSQL) oson yoki bo'sh parol bilan admin paneliga kirib bo'lmaydi."""
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "IS_LOCAL", False)
    monkeypatch.setattr(sozlamalar, "ADMIN_KEY", "admin123")
    r = client.get("/api/admin/stats", headers={"X-Admin-Key": "admin123"})
    assert r.status_code == 503 and "ADMIN_KEY" in r.json()["detail"]
    monkeypatch.setattr(sozlamalar, "ADMIN_KEY", "")
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": ""}).status_code == 503
    monkeypatch.setattr(sozlamalar, "ADMIN_KEY", "uzun-va-maxfiy-parol-2026")                    # kuchli parol: ishlaydi
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "admin123"}).status_code == 401
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "uzun-va-maxfiy-parol-2026"}).status_code == 200


def test_default_admin_key_works_only_locally(client, monkeypatch):
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "IS_LOCAL", True)
    monkeypatch.setattr(sozlamalar, "ADMIN_KEY", "")
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "admin123"}).status_code == 200
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "boshqa"}).status_code == 401


def test_env_file_token_is_loaded_before_ai_module(tmp_path):
    """.env dagi HF_TOKEN ai.py uni o'qishidan OLDIN yuklanishi kerak (avval AI .env orqali hech qachon yoqilmasdi)."""
    import os
    import shutil
    import subprocess
    import sys
    backend = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("ai.py", "chatbot.py", "hotel_info.py"):
        shutil.copy(os.path.join(backend, name), tmp_path / name)
    shutil.copytree(os.path.join(backend, "suhbat"), tmp_path / "suhbat")     # chatbot.py interfeysi suhbat/ paketini ishlatadi
    (tmp_path / ".env").write_text("HF_TOKEN=hf_sinov_token\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "HF_TOKEN"}
    out = subprocess.run([sys.executable, "-c", "import ai; print(ai.HF_TOKEN, ai.ai_enabled())"],
                         cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "hf_sinov_token True", out.stderr


def test_admin_stats_numbers(client):
    book(client, "DLX", start=10, end=12)              # 95$ x 2 = 190$
    s = client.get("/api/admin/stats", headers=ADMIN).json()
    assert s["confirmed_bookings"] == 1 and s["revenue"] == 190 and s["total_rooms"] == 84


def test_response_time_header_and_gzip(client):
    r = client.get("/api/rooms", headers={"Accept-Encoding": "gzip"})
    assert "x-process-time" in r.headers
    assert r.headers.get("content-encoding") == "gzip"


def test_rooms_have_multiple_photos(client):
    """Har bir xona turida kamida 3 ta surat (yotoqxona, hammom va h.k.) va birinchisi asosiy surat."""
    for r in client.get("/api/rooms").json():
        assert len(r["images"]) >= 3, r["code"]
        assert r["images"][0]["src"] == r["image_url"]
        assert all(i["caption"] for i in r["images"])


def test_hotel_gallery_welcome_and_balcony(client):
    """Galereya (lobby, koridor, oshxona, zal, yashil hudud), kutib olish xizmati va balkon ko'rinishi."""
    import os
    h = client.get("/api/hotel").json()
    groups = {g["group"] for g in h["gallery"]}
    assert {"Lobby", "Yo'laklar", "Restoran va oshxona", "Zallar", "Yashil hudud"} <= groups
    assert len(h["welcome"]["steps"]) == 5
    # balkon: teleminora CHAPDA, xiyobon O'NGDA (koordinatalardan hisoblangan)
    assert h["balcony_view"]["sides_ok"] is True
    # barcha surat fayllari diskda bor
    root = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
    paths = [g["src"] for g in h["gallery"]] + [s["image"] for s in h["welcome"]["steps"]] + [h["balcony_view"]["image"]]
    paths += [i["src"] for r in client.get("/api/rooms").json() for i in r["images"]]
    assert all(os.path.exists(os.path.join(root, p)) for p in paths)


def test_distances_computed_from_coordinates(client):
    d = {x["place"]: x for x in client.get("/api/hotel").json()["distances"]}
    assert 3.0 < d["Toshkent teleminorasi"]["km"] < 4.5
    assert d["Amir Temur xiyoboni va maydoni"]["km"] < 1


def test_chat_welcome_and_balcony(client):
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    a = ask("Kutib olish xizmati qanday?")
    assert "doorman" in a.lower() and "bellboy" in a.lower()
    b = ask("Balkondan teleminora ko'rinadimi?")
    assert "teleminora" in b.lower()


def test_floors_are_separated_by_guest_type(client):
    """Qavatlar toifalar bo'yicha ajratilgan: oilalar alohida qavatda, boshqa tur aralashmaydi."""
    floors = {f["floor"]: sorted(r["code"] for r in f["room_types"]) for f in client.get("/api/hotel").json()["floors"]}
    assert floors[3] == ["FAM"]                       # oilalar faqat 3-qavatda, yolg'iz boshqa tur yo'q
    assert floors[2] == ["ACC"]                       # moslashgan xonalar — liftga yaqin past qavat
    assert floors[4] == ["SGL"] and floors[7] == ["TWN"] and floors[8] == ["DLX"]
    assert floors[5] == floors[6] == ["DBL"]
    rooms = client.get("/api/rooms").json()
    fam = next(r for r in rooms if r["code"] == "FAM")
    assert fam["floors"] == "3"
    assert sum(r["quantity"] for r in rooms) == 84


def test_chat_family_floor_and_location(client):
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    assert "3-qavat" in ask("Oilam uchun qaysi qavat bor?")
    assert "teleminorasi" in ask("Mehmonxona manzili qayerda?").lower()


# ---------------- AI suhbat sifati (chatbot.py) ----------------
def chat(client, *turns):
    """turns: ketma-ket foydalanuvchi savollari; oldingi javoblar tarixga qo'shiladi. Oxirgi javobni qaytaradi."""
    messages, data = [], {}
    for q in turns:
        messages.append({"role": "user", "content": q})
        data = client.post("/api/ai/chat", json={"messages": messages}).json()
        messages.append({"role": "assistant", "content": data["answer"]})
    return data


def test_chat_airport_transfer_is_not_welcome_service(client):
    """Avval 'transfer' so'zi kutib olish xizmatiga noto'g'ri yo'naltirardi."""
    a = chat(client, "Aeroportdan transfer bormi?")["answer"]
    assert "15$" in a and "bellboy" not in a


def test_chat_named_room_and_followup_context(client):
    assert "130$" in chat(client, "Family xona qancha turadi?")["answer"]
    assert "3-qavat" in chat(client, "Family xona qancha turadi?", "va qavati?")["answer"]     # oldingi xonani eslab qoladi
    assert "narxlar" not in chat(client, "Deluxe xona haqida ayt")["answer"].lower()
    all_prices = chat(client, "Family xona qancha turadi?", "barcha xonalar narxlari")["answer"]
    assert "yakka" in all_prices and "Prezident" in all_prices                             # umumiy savol -> hamma narxlar


def test_chat_recommends_rooms_from_request(client):
    a = chat(client, "2 kishi, 100$ gacha xona tavsiya qiling")["answer"]
    assert "ikki kishilik" in a and "Prezident" not in a
    assert "nechta mehmon" in chat(client, "menga xona kerak")["answer"].lower()               # kam ma'lumot -> aniqlashtiradi


def test_chat_languages_follow_the_user(client):
    assert "Breakfast" in chat(client, "Do you have breakfast?")["answer"]
    assert "парковка" in chat(client, "Есть ли парковка?")["answer"].lower()
    assert "Assalomu" in chat(client, "Salom")["answer"]


def test_chat_suggestions_and_out_of_scope(client):
    r = chat(client, "Salom")
    assert 1 <= len(r["suggestions"]) <= 3 and all(isinstance(s, str) for s in r["suggestions"])
    off = chat(client, "bugun ob-havo qanday?")
    assert "resepshn" in off["answer"].lower() and off["suggestions"]


def test_chat_never_asks_for_or_repeats_personal_data(client):
    r = chat(client, "pasportim AB1234567")
    assert "AB1234567" not in r["answer"] and "yozmang" in r["answer"]
    assert r["source"] == "fallback"                                                          # AI'ga yuborilmaydi


def test_chat_input_validation(client):
    assert client.post("/api/ai/chat", json={"messages": []}).status_code == 422
    assert client.post("/api/ai/chat", json={"messages": [{"role": "system", "content": "x"}]}).status_code == 422
    assert client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "a" * 1001}]}).status_code == 422


# ---------------- Rasm savollari: chat suratlarni ham qaytaradi ----------------
def chat_full(client, q):
    return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()


def test_chat_photos_of_room_topic_and_general(client):
    room = chat_full(client, "Family xona rasmlari bormi?")
    assert "Oilaviy" in room["answer"] and len(room["images"]) >= 3
    assert all(i["src"].startswith("img/") for i in room["images"])
    lobby = chat_full(client, "Lobby qanday ko'rinadi?")
    assert lobby["images"] and all("lobbi/" in i["src"] for i in lobby["images"])
    general = chat_full(client, "Xonalarning rasmi bormi?")
    assert 1 <= len(general["images"]) <= 6
    ru = chat_full(client, "Покажите фото номеров")
    assert ru["images"] and "фото" in ru["answer"].lower()


def test_chat_photos_pool_is_honest_and_other_questions_have_no_images(client):
    pool = chat_full(client, "Hovuz rasmi bormi?")
    assert pool["images"] == [] and "yo'q" in pool["answer"]          # hovuz yo'q — surat ham ko'rsatilmaydi
    assert chat_full(client, "Xona narxlari qancha?")["images"] == []
    assert chat_full(client, "Nonushta bormi?")["images"] == []


def test_hf_sentiment_classifier_parses_response(monkeypatch):
    """Hugging Face tasniflash modeli javobi (label + ball) to'g'ri o'qiladi; xatoda zaxira ishlaydi."""
    import ai

    class FakeResp:
        status_code = 200
        def raise_for_status(self): pass
        def json(self): return [[{"label": "negative", "score": 0.1}, {"label": "neutral", "score": 0.2}, {"label": "positive", "score": 0.7}]]

    monkeypatch.setattr(ai, "HF_TOKEN", "hf_test")
    monkeypatch.setattr(ai.requests, "post", lambda *a, **k: FakeResp())
    assert ai.hf_sentiment("Juda yaxshi mehmonxona") == ("positive", 0.6)
    assert ai.analyze_sentiment("Juda yaxshi mehmonxona", 5)[0] == "positive"

    def boom(*a, **k):
        raise ai.requests.ConnectionError("tarmoq yo'q")
    monkeypatch.setattr(ai.requests, "post", boom)
    assert ai.hf_sentiment("Juda yaxshi") is None
    assert ai.analyze_sentiment("Ajoyib, rahmat", 5)[0] == "positive"        # zaxira (qoidalar) ishlaydi


# ---------------- Yangi: o'zbekcha nomlar, bazani yangilash, qo'shimcha chat savollari ----------------
def test_room_names_are_uzbek_and_photos_have_uzbek_paths(client):
    rooms = client.get("/api/rooms").json()
    names = {r["code"]: r["name"] for r in rooms}
    assert names["SGL"] == "Standart yakka xona" and names["FAM"] == "Oilaviy xona" and names["PRS"] == "Prezident lyuksi"
    for r in rooms:
        assert r["image_url"].startswith("img/xonalar/")                   # suratlar mavzu papkasida
        assert all(i["src"].startswith("img/") and i["src"].endswith(".jpg") for i in r["images"])
        from pathlib import Path
        frontend = Path(__file__).resolve().parents[2] / "frontend"
        assert all((frontend / i["src"]).exists() for i in r["images"]), r["code"]     # barcha xona suratlari diskda bor


def test_sync_room_display_updates_old_names_but_keeps_price():
    """Eski bazadagi nom/surat yangilanadi, narx esa o'zgarmaydi."""
    from database import SessionLocal
    from models import Room
    from seed import sync_room_display

    db = SessionLocal()
    try:
        room = db.query(Room).filter_by(code="FAM").first()
        old_price = room.price_per_night
        room.name, room.image_url, room.price_per_night = "Family xona", "img/eski-surat.jpg", old_price
        db.commit()
        assert sync_room_display(db) >= 1
        db.refresh(room)
        assert room.name == "Oilaviy xona" and room.image_url.startswith("img/xonalar/") and room.price_per_night == old_price
        assert sync_room_display(db) == 0                                 # ikkinchi marta o'zgarish yo'q
    finally:
        db.close()


def test_chat_late_arrival_discount_robot_and_president(client):
    assert "24 soat" in chat(client, "kech 2 da kelsam bo'ladimi?")["answer"]
    assert "chegirma" in chat(client, "chegirma bormi?")["answer"].lower()
    assert "inson emasman" in chat(client, "sen robotmisan?")["answer"]
    pres = chat(client, "Prezident kim?")["answer"]
    assert "tegishli emas" in pres and "320" not in pres                  # davlat rahbari haqidagi savol — xona emas
    assert "320" in chat(client, "Prezident lyuksi qancha?")["answer"]


def test_gallery_photos_exist_on_disk_and_have_uzbek_captions(client):
    from pathlib import Path
    root = Path(__file__).resolve().parents[2] / "frontend"
    gallery = client.get("/api/hotel").json()["gallery"]
    assert len(gallery) >= 30
    for g in gallery:
        assert (root / g["src"]).exists(), g["src"]                       # havola buzuq emas
        assert g["caption"] and "Family" not in g["caption"]


def test_rooms_search_rejects_reversed_dates(client):
    """Chiqish sanasi kirishdan oldin bo'lsa, qidiruv 400 qaytaradi (jimgina ishlamaydi)."""
    r = client.get(f"/api/rooms?check_in={d(12)}&check_out={d(10)}")
    assert r.status_code == 400
    assert client.get(f"/api/rooms?check_in={d(10)}&check_out={d(12)}").status_code == 200


def test_chat_services_why_location_and_offtopic_prices(client):
    """«Qanday xizmatlar», «nega aynan siz», ru/en manzil va begona narx savollari (kripto, kurs) to'g'ri ishlaydi."""
    assert "24 soat resepshn" in chat(client, "qanday xizmatlar bor?")["answer"]
    assert "Bizni tanlash" in chat(client, "nega aynan sizning mehmonxona?")["answer"]
    assert "Ташкент" in chat(client, "где находится отель?")["answer"]
    assert "Tashkent" in chat(client, "where is the hotel?")["answer"]
    for q in ("bitkoin narxi qancha", "dollar kursi qancha", "oltin narxi qancha"):
        a = chat(client, q)["answer"]
        assert "tegishli emas" in a and "55$" not in a, q                 # xona narxlari ro'yxati chiqmasligi kerak
    assert "55$" in chat(client, "xona narxlari qancha")["answer"]         # haqiqiy narx savoli buzilmagan
    assert "To'lov" in chat(client, "bitkoin bilan to'lasam bo'ladimi?")["answer"]


def test_ai_search_understands_russian_english_and_word_numbers(client):
    """AI qidiruvning zaxira tahlilchisi ru/en matn va so'z bilan yozilgan sonlarni ham tushunadi."""
    import ai
    f = ai.parse_request_fallback("для семьи из 4 человек с балконом")
    assert f["guests"] == 4 and "balkon" in f["amenities"] and f["audience"] == "family"
    f = ai.parse_request_fallback("room for 2 with balcony under 100$")
    assert f["guests"] == 2 and f["max_price"] == 100 and "balkon" in f["amenities"]
    assert ai.parse_request_fallback("eng arzon xona bitta kishi")["guests"] == 1
    assert ai.parse_request_fallback("for 2 nights")["guests"] is None          # "2 kecha" mehmon soni emas
    assert ai.parse_request_fallback("на 2 ночи для пары")["guests"] is None


def test_sentiment_fallback_handles_negation(client):
    import ai
    assert ai._sentiment_fallback("Yaxshi emas", 2)[0] == "negative"
    assert ai._sentiment_fallback("not good at all", 2)[0] == "negative"
    assert ai._sentiment_fallback("Juda yaxshi va toza", 5)[0] == "positive"
    assert ai._sentiment_fallback("Terrible, dirty and noisy", 1)[0] == "negative"


def test_ai_recommend_rejects_reversed_dates(client):
    r = client.post("/api/ai/recommend", json={"text": "2 kishi", "check_in": d(12), "check_out": d(10)})
    assert r.status_code == 400
    assert client.post("/api/ai/recommend", json={"text": "2 kishi", "check_in": d(10), "check_out": d(12)}).status_code == 200


def test_chat_greeting_with_question_and_spelling_variants(client):
    assert "Wi-Fi" in chat(client, "Salom, do you have wifi?")["answer"]       # salom + savol -> savolga javob
    assert "Nonushta" in chat(client, "rahmat, nonushta bormi?")["answer"]
    assert "Assalomu alaykum" in chat(client, "Salom")["answer"]               # yolg'iz salom -> salomlashish
    assert "55$" in chat(client, "xonalar narhi kancha")["answer"]             # imlo xatosi bilan ham narx


def test_parallel_bookings_never_exceed_room_quantity(client):
    """Ikki kishi BIR VAQTDA oxirgi xonani bossa — faqat biri olishi kerak (double booking bo'lmasin)."""
    from concurrent.futures import ThreadPoolExecutor
    from database import SessionLocal
    from models import Room
    room_id = rid(client, "DLX")
    db = SessionLocal()
    db.get(Room, room_id).quantity = 2
    db.commit()
    db.close()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda i: book(client, room_id, email=f"mehmon{i}@mail.com").status_code, range(8)))
    assert results.count(200) == 2, results
    assert results.count(409) == 6, results


def test_rate_limit_blocks_too_many_requests(client, monkeypatch):
    """Bir IP daqiqada chegaradan ko'p so'rov yuborsa — 429. Boshqa IP va boshqa bo'limga ta'sir qilmaydi."""
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "RATE_LIMIT", 3)
    for _ in range(3):
        assert client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "salom"}]}).status_code == 200
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "salom"}]})
    assert r.status_code == 429 and "Retry-After" in r.headers
    # AI cheklangan, lekin xonalar ro'yxati va boshqa IP ishlayapti
    assert client.get("/api/rooms").status_code == 200
    other = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "salom"}]},
                        headers={"X-Forwarded-For": "203.0.113.7"})
    assert other.status_code == 200
    # bron kodini taxmin qilish ham cheklanadi
    for _ in range(3):
        client.get("/api/bookings", params={"email": "a@b.com", "code": "SR-2026-00001"})
    assert client.get("/api/bookings", params={"email": "a@b.com", "code": "SR-2026-00001"}).status_code == 429


def _chat(client, *messages):
    """Suhbat: har xabardan keyin javobni tarixga qo'shib yuboradi; oxirgi javob matnini qaytaradi."""
    history, answer = [], ""
    for text in messages:
        history.append({"role": "user", "content": text})
        answer = client.post("/api/ai/chat", json={"messages": history}).json()["answer"]
        history.append({"role": "assistant", "content": answer})
    return answer


def test_chat_language_switch_command(client):
    """«Rus tilida javob ber» — mavzudan tashqari deb rad etilmaydi: til almashadi va keyingi javoblar ham shu tilda."""
    cyr = lambda s: sum("Ѐ" <= c <= "ӿ" for c in s) / max(1, len([c for c in s if c.isalpha()])) > 0.6
    assert cyr(_chat(client, "rus tilida javob ber"))                          # tasdiqlash xabari ruscha
    assert cyr(_chat(client, "nonushta bormi?", "rus tilida javob ber"))      # oldingi savolga ruscha javob
    assert cyr(_chat(client, "rus tilida javob ber", "parkovka bormi?"))       # keyingi savollar ham ruscha
    back = _chat(client, "rus tilida javob ber", "parkovka bormi?", "o'zbekcha javob ber", "nonushta bormi?")
    assert not cyr(back) and "Nonushta" in back                                # o'zbekchaga qaytish
    assert "Sure" in _chat(client, "answer in english please")
    # oddiy savol buyruq emas: «ruscha gapiradigan xodim bormi?» o'zbekcha javob oladi
    assert not cyr(_chat(client, "ruscha gapiradigan xodim bormi?"))


def _own(booking):
    """Bronni ko'rish/o'zgartirish uchun email + kod parametrlari."""
    return {"email": booking["guest_email"], "code": booking["code"]}


def test_update_booking_dates_guests_phone_and_price(client):
    b = book(client, "DLX", 10, 12).json()
    r = client.patch(f"/api/bookings/{b['id']}", params=_own(b),
                     json={"check_in": d(20), "check_out": d(23), "guests": 1, "guest_phone": "+998 90 123 45 67"})
    assert r.status_code == 200, r.text
    new = r.json()
    assert new["check_in"] == d(20) and new["check_out"] == d(23) and new["guests"] == 1
    assert new["guest_phone"] == "+998 90 123 45 67"
    assert new["total_price"] == b["total_price"] // 2 * 3          # 2 kecha -> 3 kecha: narx qayta hisoblandi
    assert new["code"] == b["code"] and new["status"] == "confirmed"


def test_update_booking_ignores_own_dates_when_checking_availability(client):
    """Xona turidan bitta xona bor: o'z bronini uzaytirganda u "band" hisoblanmasligi kerak."""
    from database import SessionLocal
    from models import Room
    room_id = rid(client, "DLX")
    db = SessionLocal()
    db.get(Room, room_id).quantity = 1
    db.commit()
    db.close()
    b = book(client, room_id, 10, 12).json()
    assert client.patch(f"/api/bookings/{b['id']}", params=_own(b), json={"check_out": d(13)}).status_code == 200
    # boshqa mehmonning bronini bosib o'tib bo'lmaydi: eski bron o'zgarmay qoladi
    other = book(client, room_id, 20, 22, email="boshqa@mail.com").json()
    r = client.patch(f"/api/bookings/{b['id']}", params=_own(b), json={"check_in": d(19), "check_out": d(21)})
    assert r.status_code == 409
    still = client.get("/api/bookings", params=_own(b)).json()[0]
    assert still["check_in"] == d(10) and still["check_out"] == d(13)
    assert other["id"] != b["id"]


def test_update_booking_rules_and_owner_check(client):
    b = book(client, "FAM", 10, 12).json()
    url = f"/api/bookings/{b['id']}"
    assert client.patch(url, params={"email": b["guest_email"], "code": "SR-2026-09999"}, json={"guests": 1}).status_code == 404
    assert client.patch(url, params={"email": "begona@mail.com", "code": b["code"]}, json={"guests": 1}).status_code == 404
    assert client.patch(url, params=_own(b), json={"check_in": d(-3), "check_out": d(2)}).status_code == 400   # o'tgan sana
    assert client.patch(url, params=_own(b), json={"check_out": d(9)}).status_code == 400                      # chiqish < kirish
    assert client.patch(url, params=_own(b), json={"guests": 50}).status_code == 422                           # juda ko'p
    assert client.patch(url, params=_own(b), json={"guest_phone": "123"}).status_code == 422                   # noto'g'ri telefon
    assert client.post(f"{url}/cancel", params=_own(b)).status_code == 200
    r = client.patch(url, params=_own(b), json={"guests": 1})
    assert r.status_code == 400 and "Bekor qilingan" in r.json()["detail"]


def test_update_booking_change_room_type(client):
    """Xona turini almashtirish: narx yangi xona narxi bilan hisoblanadi, sig'im va bandlik yangi xona bo'yicha tekshiriladi."""
    b = book(client, "DLX", 10, 12).json()
    url = f"/api/bookings/{b['id']}"
    sgl, fam = rid(client, "SGL"), rid(client, "FAM")
    assert client.patch(url, params=_own(b), json={"room_id": sgl}).status_code == 400          # yakka xonaga 2 kishi sig'maydi
    assert client.patch(url, params=_own(b), json={"room_id": 99999}).status_code == 404
    r = client.patch(url, params=_own(b), json={"room_id": fam, "guests": 4})
    assert r.status_code == 200, r.text
    new = r.json()
    fam_price = next(x["price_per_night"] for x in client.get("/api/rooms").json() if x["id"] == fam)
    assert new["room_id"] == fam and new["total_price"] == 2 * fam_price and new["room_name"] != b["room_name"]
    # yangi xona turi to'la bo'lsa — o'zgartirib bo'lmaydi, eski bron joyida qoladi
    from database import SessionLocal
    from models import Room
    db = SessionLocal()
    db.get(Room, sgl).quantity = 1
    db.commit()
    db.close()
    book(client, sgl, 10, 12, guests=1, email="boshqa@mail.com")
    assert client.patch(url, params=_own(b), json={"room_id": sgl, "guests": 1}).status_code == 409
    assert client.get("/api/bookings", params=_own(b)).json()[0]["room_id"] == fam


def test_chat_many_languages_in_fallback_mode(client):
    """Istalgan til so'ralganda rad etilmaydi: shu tilda izoh + rus/ingliz javob; yozuv turi bo'yicha ham taniladi."""
    from chatbot import EXTRA_LANGS, LANG_NAMES, lang_command
    assert len(EXTRA_LANGS) + 3 >= 19                                           # uz, ru, en + 16 ta qo'shimcha til
    for code in ("kk", "ky", "tg", "tk", "kaa", "ug"):                          # O'rta Osiyo tillari
        assert code in EXTRA_LANGS
        for name in LANG_NAMES[code][:3]:
            assert lang_command(f"{name} javob ber") == code, (code, name)
    ans = _chat(client, "nonushta bormi?", "qozoq tilida javob ber")
    assert ans.startswith(EXTRA_LANGS["kk"]["intro"]) and "Завтрак" in ans         # qozoqcha izoh + ruscha javob
    assert _chat(client, "xitoy tilida yoz").startswith(EXTRA_LANGS["zh"]["intro"])
    assert _chat(client, "你好").startswith(EXTRA_LANGS["zh"]["intro"])             # yozuv turi bo'yicha aniqlandi
    assert _chat(client, "can you answer in turkish?").startswith(EXTRA_LANGS["tr"]["intro"])
    langs = _chat(client, "nechta tilda yoza olasan")                           # javob: qaysi tillar borligi
    assert "qozoq" in langs and "qoraqalpoq" in langs and "xitoy" in langs
    assert "Nonushta" in _chat(client, "qozoq tilida javob ber", "o'zbekcha javob ber", "nonushta bormi?")   # qaytish


# ---------------- Bandlik kalendari va bitta mehmon cheklovi ----------------
def test_room_calendar_shows_free_rooms_per_night(client):
    """Kalendar har kecha nechta xona bo'shligini ko'rsatadi (PRS: jami 2 ta)."""
    prs = rid(client, "PRS")
    book(client, "PRS", start=10, end=12)
    cal = client.get(f"/api/rooms/{prs}/calendar?days=15").json()
    assert cal["quantity"] == 2 and len(cal["nights"]) == 15
    free = {n["date"]: n["free"] for n in cal["nights"]}
    assert free[d(9)] == 2 and free[d(10)] == 1 and free[d(11)] == 1 and free[d(12)] == 2   # chiqish kuni yana bo'sh
    book(client, "PRS", start=11, end=13, email="b@mail.com", doc_number="AC7654321")
    free = {n["date"]: n["free"] for n in client.get(f"/api/rooms/{prs}/calendar?days=15").json()["nights"]}
    assert free[d(11)] == 0 and free[d(12)] == 1
    # o'tgan sanadan so'ralsa ham bugundan boshlanadi; juda uzoq davr va noma'lum xona rad etiladi
    assert client.get(f"/api/rooms/{prs}/calendar?start={d(-5)}&days=3").json()["start"] == d(0)
    assert client.get(f"/api/rooms/{prs}/calendar?days=500").status_code == 422
    assert client.get("/api/rooms/999/calendar").status_code == 404


def test_one_guest_max_rooms_for_same_dates(client):
    """Bitta mehmon bir xil sanalarga ko'pi bilan 3 ta xona oladi; emailni almashtirsa ham hujjat raqami bo'yicha taniladi."""
    for code in ("SGL", "DBL", "TWN"):
        assert book(client, code, start=10, end=12, guests=1).status_code == 200
    r = book(client, "DLX", start=11, end=13)
    assert r.status_code == 409 and "ko'pi bilan 3 ta xona" in r.json()["detail"]
    r = book(client, "DLX", start=10, end=12, email="boshqa@mail.com")             # boshqa email, lekin o'sha pasport
    assert r.status_code == 409
    assert book(client, "DLX", start=12, end=14).status_code == 200               # 12-kuni hamma chiqadi — yangi sanalar
    other = book(client, "DLX", start=10, end=12, email="vali@mail.com", doc_number="AD1111111")
    assert other.status_code == 200                                                 # boshqa mehmonga ta'sir qilmaydi
    assert any("nechta xona" in p["title"] for p in client.get("/api/hotel").json()["policies"])
    assert client.get("/api/hotel").json()["booking_limits"] == {"same_dates": 3, "active": 5}


def test_one_guest_max_active_bookings(client):
    """Jami faol bronlar 5 tadan oshmaydi; bittasini bekor qilsa, yana bron qila oladi."""
    codes = []
    for i in range(5):
        r = book(client, "SGL", start=10 + i * 3, end=11 + i * 3, guests=1)
        assert r.status_code == 200
        codes.append(r.json())
    r = book(client, "SGL", start=40, end=41, guests=1)
    assert r.status_code == 409 and "5 ta faol bron" in r.json()["detail"]
    first = codes[0]
    client.post(f"/api/bookings/{first['id']}/cancel", params={"email": "ali@mail.com", "code": first["code"]})
    assert book(client, "SGL", start=40, end=41, guests=1).status_code == 200


def test_update_booking_respects_guest_limit(client):
    """Bronni boshqa sanaga ko'chirganda ham cheklov ishlaydi (o'z broni hisobga olinmaydi)."""
    for code in ("SGL", "DBL", "TWN"):
        assert book(client, code, start=10, end=12, guests=1).status_code == 200
    moved = book(client, "DLX", start=20, end=22).json()
    q = {"email": "ali@mail.com", "code": moved["code"]}
    r = client.patch(f"/api/bookings/{moved['id']}", params=q, json={"check_in": d(10), "check_out": d(12)})
    assert r.status_code == 409 and "Bron o'zgarmadi" in r.json()["detail"]
    assert client.patch(f"/api/bookings/{moved['id']}", params=q, json={"check_in": d(21), "check_out": d(23)}).status_code == 200


def test_chat_explains_room_limit_per_guest(client):
    for q in ("Bitta odam nechta xona bron qila oladi?", "Guruh uchun 6 ta xona kerak", "How many rooms can I book?"):
        answer = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
        assert "3" in answer and ("resepshn" in answer or "reception" in answer), (q, answer)


def test_groq_is_used_first_and_gets_reasoning_budget(monkeypatch):
    """GROQ_API_KEY bo'lsa so'rov Groq'ga ketadi (HF emas); gpt-oss uchun o'ylashga zaxira joy beriladi."""
    import ai
    sent = {}

    class Javob:
        status_code = 200
        def raise_for_status(self): pass
        def json(self): return {"choices": [{"message": {"content": "Salom!"}}]}

    def soxta_post(url, headers, json, timeout):
        sent.update(url=url, auth=headers["Authorization"], body=json)
        return Javob()

    monkeypatch.setattr(ai, "GROQ_API_KEY", "gsk_test")
    monkeypatch.setattr(ai, "HF_TOKEN", "hf_test")
    monkeypatch.setattr(ai, "_chat_paused_until", 0.0)
    monkeypatch.setattr(ai, "_model_paused_until", {})
    monkeypatch.setattr(ai.requests, "post", soxta_post)
    assert ai.ai_enabled() is True
    assert ai.active_model() == "Groq: openai/gpt-oss-120b, openai/gpt-oss-20b"
    assert ai.ai_chat([{"role": "user", "content": "salom"}], max_tokens=100) == "Salom!"
    assert sent["url"] == ai.GROQ_URL and sent["auth"] == "Bearer gsk_test"
    assert sent["body"]["max_tokens"] == 400 and sent["body"]["reasoning_effort"] == "low"

    monkeypatch.setattr(ai, "GROQ_API_KEY", "")          # Groq kaliti yo'q -> Hugging Face
    assert ai.active_model().startswith("Hugging Face")


def test_rate_limit_switches_to_next_model(monkeypatch):
    """429 (daqiqalik limit): savol keyingi modelga ketadi; hamma model limitda bo'lsa — zaxira, ko'pi bilan 1 daqiqaga."""
    import ai
    javoblar, modellar = [], []

    class Javob:
        def __init__(self, kod, kutish=None):
            self.status_code, self.headers = kod, ({"retry-after": kutish} if kutish else {})
        def raise_for_status(self):
            if self.status_code >= 400:
                raise ai.requests.HTTPError(str(self.status_code))
        def json(self): return {"choices": [{"message": {"content": "Javob"}}]}

    def soxta_post(url, headers, json, timeout):
        modellar.append(json["model"])
        return javoblar.pop(0)

    monkeypatch.setattr(ai, "GROQ_API_KEY", "gsk_test")
    monkeypatch.setattr(ai, "GROQ_MODELS", ["model-a", "model-b"])
    monkeypatch.setattr(ai, "_chat_paused_until", 0.0)
    monkeypatch.setattr(ai, "_model_paused_until", {})
    monkeypatch.setattr(ai.requests, "post", soxta_post)

    javoblar[:] = [Javob(429, "40"), Javob(200)]                # a limitda -> b javob beradi
    assert ai.ai_chat([{"role": "user", "content": "salom"}]) == "Javob"
    assert modellar == ["model-a", "model-b"]

    modellar.clear(); javoblar[:] = [Javob(200)]                # a dam olyapti -> to'g'ridan-to'g'ri b
    assert ai.ai_chat([{"role": "user", "content": "salom"}]) == "Javob"
    assert modellar == ["model-b"]

    javoblar[:] = [Javob(429, "500")]                           # b ham limitda -> zaxira; dam olish 60 s dan oshmaydi
    assert ai.ai_chat([{"role": "user", "content": "salom"}]) is None
    assert ai._model_paused_until["model-b"] - ai.time.time() <= 61


def test_uzbek_question_with_english_word_stays_uzbek():
    """"Check-in soat nechada?" — inglizcha so'z bo'lsa ham savol o'zbekcha: takliflar ham o'zbekcha bo'lishi kerak."""
    from suhbat.matn import detect_lang
    assert detect_lang("Check-in soat nechada?") == "uz"
    assert detect_lang("Wi-Fi bepulmi, parking bormi?") == "uz"
    assert detect_lang("What time is check-in?") == "en"


def test_rooms_search_uses_same_rules_as_booking(client):
    """Xona qidiruvi bron qilish qoidalari bilan bir xil: o'tgan sana, 30 kechadan ko'p, 1 yildan uzoq — rad etiladi."""
    bugun = sozlamalar.bugun()
    otgan = client.get(f"/api/rooms?check_in={bugun - timedelta(days=3)}&check_out={bugun}")
    assert otgan.status_code == 400 and "o'tib ketgan" in otgan.json()["detail"]
    uzun = client.get(f"/api/rooms?check_in={d(10)}&check_out={d(41)}")                # 31 kecha
    assert uzun.status_code == 400 and "30 kecha" in uzun.json()["detail"]
    assert client.get(f"/api/rooms?check_in={d(10)}&check_out={d(40)}").status_code == 200   # roppa-rosa 30 kecha — mumkin
    assert client.get(f"/api/rooms?check_in={d(400)}&check_out={d(402)}").status_code == 400  # 1 yildan uzoq
    assert client.get(f"/api/rooms?check_in={bugun}&check_out={d(1)}").status_code == 200     # bugundan — mumkin


def test_rooms_search_rejects_bad_guests_and_price(client):
    """Mehmonlar soni 1–10 (bron formasi bilan bir xil), narx chegarasi musbat bo'lishi kerak."""
    for yomon in ("guests=-3", "guests=0", "guests=11", "max_price=0", "max_price=-50"):
        assert client.get(f"/api/rooms?{yomon}").status_code == 422, yomon
    assert client.get("/api/rooms?guests=10").status_code == 200
    assert client.get("/api/rooms?max_price=100").status_code == 200


def test_ai_recommend_uses_same_date_rules(client):
    bugun = sozlamalar.bugun()
    r = client.post("/api/ai/recommend", json={"text": "2 kishi", "check_in": str(bugun - timedelta(days=2)), "check_out": str(bugun)})
    assert r.status_code == 400
    assert client.post("/api/ai/recommend", json={"text": "2 kishi", "check_in": d(10), "check_out": d(45)}).status_code == 400


def test_english_ai_refusal_replaced_with_question_language(client, monkeypatch):
    """Model o'zbekcha/ruscha savolga inglizcha rad javob bersa, o'sha tildagi tayyor muloyim javob qaytadi."""
    import ai
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "I’m sorry, but I can’t help with that.")
    uz = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Bitcoin sotib olsam bo'ladimi?"}]}).json()
    assert uz["source"] == "fallback" and "sorry" not in uz["answer"].lower() and "mehmonxona" in uz["answer"]
    ru = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Стоит ли купить биткоин?"}]}).json()
    assert ru["source"] == "fallback" and "sorry" not in ru["answer"].lower()
    # Inglizcha savolga inglizcha javob — o'zgarmaydi
    en = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "What is the best crypto to buy?"}]}).json()
    assert en["source"] == "ai"


def test_normal_ai_answer_is_not_treated_as_refusal(monkeypatch):
    import ai
    assert ai.is_english_refusal("I'm sorry, but I can't help with that.")
    assert ai.is_english_refusal("Sorry, but I cannot assist with that request.")
    assert not ai.is_english_refusal("Salom! Ha, nonushta xona narxiga kiritilgan.")
    assert not ai.is_english_refusal("Check-in soat 14:00 dan, check-out 12:00 gacha.")
    assert not ai.is_english_refusal("Kechirasiz, bu savol mehmonxona mavzusiga kirmaydi.")


def test_russian_question_gets_russian_answer(client, monkeypatch):
    """Ruscha savolga AI o'zbekcha javob bersa, tayyor ruscha javob qaytadi; ruscha AI javobi o'zgarmaydi."""
    import ai
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Uzr, bu savol mehmonxona mavzusiga tegishli emas.")
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Стоит ли купить биткоин?"}]}).json()
    assert r["source"] == "fallback" and any("Ѐ" <= c <= "ӿ" for c in r["answer"])
    # O'zbek kirill yozuvidagi javob ham ruscha emas (jonli saytda shunday javob kelgan edi)
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Увы, бу саволимизга жавоб бериш имконим йўқ, чунки биз фақат мехмонхона хизматлари бўйича ёрдам берамиз.")
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Стоит ли купить биткоин?"}]}).json()
    assert r["source"] == "fallback" and "ў" not in r["answer"] and "қ" not in r["answer"]
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Завтрак (шведский стол) с 07:00 до 10:30, Wi-Fi бесплатный.")
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Есть ли завтрак?"}]}).json()
    assert r["source"] == "ai" and r["answer"].startswith("Завтрак")


def test_api_security_headers(client):
    r = client.get("/api/rooms")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    assert r.headers["referrer-policy"] == "no-referrer"
    assert client.get("/docs").status_code == 200          # Swagger hujjati ishlashda davom etadi


def test_admin_key_guessing_is_locked_after_too_many_failures(client, monkeypatch):
    """Admin kalitini ko'p marta xato yuborish — 429 (to'g'ri kalit ham qisqa vaqt qulflanadi); IP almashtirib ham o'tib bo'lmaydi."""
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "ADMIN_FAIL_LIMIT", 3)
    for i in range(3):
        r = client.get("/api/admin/stats", headers={"X-Admin-Key": f"xato{i}", "X-Forwarded-For": f"198.51.100.{i}"})
        assert r.status_code == 401
    r = client.get("/api/admin/stats", headers={"X-Admin-Key": "yana-xato", "X-Forwarded-For": "198.51.100.99"})
    assert r.status_code == 429 and "Retry-After" in r.headers
    assert client.get("/api/admin/stats", headers={"X-Admin-Key": "test-key"}).status_code == 429


def test_admin_correct_key_works_and_does_not_count_as_failure(client, monkeypatch):
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "ADMIN_FAIL_LIMIT", 2)
    for _ in range(5):
        assert client.get("/api/admin/stats", headers={"X-Admin-Key": "test-key"}).status_code == 200


def test_booking_lookup_has_global_limit_even_with_spoofed_ip(client, monkeypatch):
    """Bron kodini taxmin qilish: har so'rovda boshqa X-Forwarded-For yuborilsa ham umumiy chegara to'xtatadi."""
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "LOOKUP_GLOBAL_LIMIT", 4)
    codes = [client.get("/api/bookings", params={"email": "a@b.com", "code": f"SR-2026-{i:05d}"},
                        headers={"X-Forwarded-For": f"203.0.113.{i}"}).status_code for i in range(6)]
    assert codes[:4] == [200] * 4 and codes[4:] == [429, 429], codes


def test_chat_credit_and_loan_questions_are_offtopic(client):
    """"Kreditim bor, qanday qaytaraman?" bronni bekor qilish qoidasi emas, mavzudan tashqari javob olishi kerak."""
    for q in ("Mening kreditim 500 dollar, qanday qaytaraman?", "ipoteka qarzini qanday to'layman?", "как погасить кредит?"):
        a = chat(client, q)["answer"]
        assert "bekor" not in a.lower() and "24 soat oldin" not in a, q
    assert "bekor" in chat(client, "bronni bekor qilsam pul qaytadimi?")["answer"].lower()     # haqiqiy savol buzilmagan


def test_russian_question_ukrainian_answer_is_replaced(client, monkeypatch):
    """Ruscha savolga model ukraincha javob bersa (jonli saytda kelgan), tayyor ruscha javob qaytadi."""
    import ai
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Семейний номер (family) коштує 130 $ за ніч.")
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "Сколько стоит семейный номер?"}]}).json()
    assert r["source"] == "fallback" and "ніч" not in r["answer"] and "і" not in r["answer"]


def test_english_question_gets_english_answer(client, monkeypatch):
    """Inglizcha savolga model o'zbekcha yoki ruscha javob bersa — tayyor inglizcha javob; inglizcha AI javobi o'zgarmaydi."""
    import ai
    q = {"messages": [{"role": "user", "content": "Can I bring my pet?"}]}
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Salom! Afsuski, mehmonxonamizda uy hayvonlari qabul qilinmaydi.")
    r = client.post("/api/ai/chat", json=q).json()
    assert r["source"] == "fallback" and "Pets" in r["answer"]
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Домашние животные не допускаются.")
    assert client.post("/api/ai/chat", json=q).json()["source"] == "fallback"
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Sorry, pets are not allowed, but guide dogs are welcome.")
    r = client.post("/api/ai/chat", json=q).json()
    assert r["source"] == "ai" and r["answer"].startswith("Sorry, pets")


def test_clearly_not_english_has_no_false_alarm_on_short_english():
    import ai
    assert not ai.clearly_not_english("I'm sorry, but I can't help with that.")
    assert not ai.clearly_not_english("Standart ikki kishilik xona costs 70$ per night.")
    assert ai.clearly_not_english("Salom! Afsuski, mehmonxonamizda uy hayvonlari qabul qilinmaydi.")
    assert ai.clearly_not_english("Домашние животные не допускаются.")
    # jonli saytda kelgan o'zbekcha javob (inglizcha "Is breakfast included?" savoliga)
    assert ai.clearly_not_english("Nonushta har kuni 07:00–10:30 da shved stoli shaklida narxga kiritilgan.")
    assert ai.clearly_not_english("Ha, bepul Wi-Fi barcha xonalarda mavjud.")
    assert not ai.clearly_not_english("We’re sorry, but we do not accept pets in Silk Road Grand Hotel.")
    assert not ai.clearly_not_english("Check-in is from 14:00, check-out until 12:00. Early check-in is subject to availability.")
    assert not ai.clearly_not_english("The Presidential Suite has two bedrooms and a jacuzzi; it costs 320$ per night.")


def test_bring_pet_question_is_about_pets_not_late_arrival(client):
    """"Uy hayvoni bilan kelsam bo'ladimi?" — hayvonlar qoidasi; kechasi kelish savoli esa avvalgidek ishlaydi."""
    for q in ("Uy hayvoni bilan kelsam bo'ladimi?", "mushugim bilan kelsam bo'ladimi", "itim bilan kelsam mumkinmi"):
        assert "hayvon" in chat(client, q)["answer"].lower(), q
    assert "24 soat" in chat(client, "kechasi kelsam bo'ladimi?")["answer"]
    assert "24 soat" in chat(client, "kech kelsam bo'ladimi?")["answer"]


def test_phone_allows_brackets_and_rejects_same_digit_numbers(client):
    """"+998 (90) 123-45-67" qabul qilinadi; "0000000000" kabi hamma raqami bir xil telefon rad etiladi."""
    assert book(client, room_id=2, guest_phone="+998 (90) 123-45-67").status_code == 200
    for bad in ("0000000000", "+999 999 99 99", "(90) 123-45-67a"):
        r = book(client, room_id=2, email="boshqa@mail.com", guest_phone=bad)
        assert r.status_code == 422, bad


def test_home_page_static_cards_and_facts_match_database(client):
    """index.html dagi tayyor kartochkalar va faktlar (server javobisiz ko'rinadigan) bazadagi ma'lumot bilan bir xil."""
    import re
    from pathlib import Path
    html = (Path(__file__).resolve().parents[2] / "frontend" / "index.html").read_text(encoding="utf-8")
    rooms = {r["id"]: r for r in client.get("/api/rooms").json()}
    cards = re.findall(r'data-xona="(\d+)">([^<]+)</a></h3>\s*<ul class="xona-xossa"><li>(\d+) kishigacha</li><li>(\d+) m²</li>'
                       r'<li>([^<]+)-qavat</li></ul>\s*<div class="xona-past"><span class="narx">\$(\d+)', html)
    assert len(cards) == 4
    for rid_, name, cap, size, floors, price in cards:
        r = rooms[int(rid_)]
        assert (name, int(cap), int(size), floors, int(price)) == (r["name"], r["capacity"], r["size_m2"], r["floors"], r["price_per_night"])
    h = client.get("/api/hotel").json()
    park = next(d for d in h["distances"] if d["place"].startswith("Amir Temur"))
    assert f"Amir Temur xiyobonigacha {round(park['km'] * 1000)} m" in html
    for fakt in (f"{h['stars']} yulduzli", f"{h['floors_above']} qavat va {h['floors_below']} yer osti qavat, {h['elevators']} ta lift",
                 f"{h['rooms_total']} ta xona, {h['room_types']} xil tur", f"{h['check_in']} dan, {h['check_out']} gacha", ", ".join(h["languages"])):
        assert fakt in html, fakt


def test_fitness_has_separate_women_and_men_gyms(client):
    """Ayollar va erkaklar uchun alohida fitnes zallari: /api/hotel, qavatlar va AI matnida bor."""
    h = client.get("/api/hotel").json()
    zones = {z["key"]: z for z in h["fitness"]["zones"]}
    assert set(zones) == {"ayollar", "erkaklar"}
    for z in zones.values():
        assert z["area_m2"] > 20 and len(z["equipment"]) >= 4           # Hotelstars: 20 m² dan katta, 4 dan ortiq trenajyor
    assert any(g["group"] == "Sport va fitnes" for g in h["facilities"])
    assert "fitnes zallari" in next(f["what"] for f in h["floors"] if f["floor"] == 2)
    import hotel_info
    assert "Ayollar fitnes zali" in hotel_info.hotel_text(84) and "Erkaklar fitnes zali" in hotel_info.hotel_text(84)


def test_fitness_photos_exist_with_credits_and_show_in_chat(client):
    """Har bir fitnes zalining suratlari diskda bor, muallifi ko'rsatilgan, galereyada va AI suhbatda chiqadi."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[2] / "frontend"
    h = client.get("/api/hotel").json()
    credited = {c["file"] for c in h["photo_credits"]}
    for z in h["fitness"]["zones"]:
        assert len(z["photos"]) >= 2, z["key"]
        for p in z["photos"]:
            assert (root / p["src"]).exists(), p["src"]                       # havola buzuq emas
            assert p["src"].removeprefix("img/") in credited                   # muallif yozilgan
            assert p["caption"]
    assert sum(g["group"] == "Sport zal" for g in h["gallery"]) == 4
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "sport zal rasmlarini ko'rsating"}]}).json()
    assert r["images"] and all(i["src"].startswith("img/fitnes/") for i in r["images"])


def test_chat_answers_about_gym_in_three_languages(client):
    for q, must in (("sport zal bormi?", "ayollar va erkaklar"), ("Ayollar uchun fitnes zal bormi?", "Ayollar fitnes zali"),
                    ("Есть ли спортзал для женщин?", "для женщин"), ("Is there a gym?", "women")):
        assert must in chat(client, q)["answer"], q
    assert "konferensiya" in chat(client, "konferensiya zali bormi?")["answer"].lower()     # zal so'zi boshqa mavzuni buzmadi
    assert "basseyn" in chat(client, "basseyn bormi?")["answer"]


# ---------------- Resepshn: QR-kod va "Mehmon keldi" ----------------
def _yangi_bron(client, start=0, end=2, email="qr@mail.com"):
    r = book(client, room="DBL", start=start, end=end, email=email)
    assert r.status_code == 200, r.text
    return r.json()


def test_booking_qr_code_needs_email_and_code(client):
    b = _yangi_bron(client)
    q = {"email": b["guest_email"], "code": b["code"]}
    r = client.get(f"/api/bookings/{b['id']}/qr", params=q)
    assert r.status_code == 200
    d = r.json()
    assert d["svg"].startswith("<svg") and "<?xml" not in d["svg"]
    assert d["url"].endswith(f"/admin.html#bron={b['code']}")
    assert client.get(f"/api/bookings/{b['id']}/qr", params={**q, "email": "begona@mail.com"}).status_code == 404
    client.post(f"/api/bookings/{b['id']}/cancel", params=q)
    assert client.get(f"/api/bookings/{b['id']}/qr", params=q).status_code == 400          # bekor qilingan bronga QR yo'q


def test_reception_find_check_in_and_check_out(client):
    b = _yangi_bron(client)
    assert client.get("/api/admin/bookings/find", params={"code": b["code"]}).status_code == 401      # kalitsiz — yo'q
    f = client.get("/api/admin/bookings/find", params={"code": b["code"].lower()}, headers=ADMIN)
    assert f.status_code == 200 and f.json()["id"] == b["id"] and f.json()["checked_in_at"] is None
    assert client.get("/api/admin/bookings/find", params={"code": "SR-2026-99999"}, headers=ADMIN).status_code == 404
    today = client.get("/api/admin/today", headers=ADMIN).json()
    assert [x["id"] for x in today["arrivals"]] == [b["id"]] and today["in_house"] == []
    assert client.post(f"/api/admin/bookings/{b['id']}/check-out", headers=ADMIN).status_code == 409   # hali kelmagan
    r = client.post(f"/api/admin/bookings/{b['id']}/check-in", headers=ADMIN)
    assert r.status_code == 200 and r.json()["checked_in_at"]
    assert client.post(f"/api/admin/bookings/{b['id']}/check-in", headers=ADMIN).status_code == 409    # ikki marta emas
    today = client.get("/api/admin/today", headers=ADMIN).json()
    assert today["arrivals"] == [] and [x["id"] for x in today["in_house"]] == [b["id"]]
    r = client.post(f"/api/admin/bookings/{b['id']}/check-out", headers=ADMIN)
    assert r.status_code == 200 and r.json()["checked_out_at"]
    assert client.get("/api/admin/today", headers=ADMIN).json()["in_house"] == []


def test_check_in_rules_and_guest_cannot_cancel_after_arrival(client):
    erta = _yangi_bron(client, start=5, end=7, email="erta@mail.com")
    r = client.post(f"/api/admin/bookings/{erta['id']}/check-in", headers=ADMIN)
    assert r.status_code == 409 and "Hali erta" in r.json()["detail"]
    b = _yangi_bron(client)
    q = {"email": b["guest_email"], "code": b["code"]}
    client.post(f"/api/admin/bookings/{b['id']}/check-in", headers=ADMIN)
    r = client.post(f"/api/bookings/{b['id']}/cancel", params=q)
    assert r.status_code == 400 and "joylashgan" in r.json()["detail"]
    r = client.patch(f"/api/bookings/{b['id']}", params=q, json={"guests": 1})
    assert r.status_code == 400 and "joylashgan" in r.json()["detail"]
    bekor = _yangi_bron(client, email="bekor@mail.com")
    client.post(f"/api/bookings/{bekor['id']}/cancel", params={"email": bekor["guest_email"], "code": bekor["code"]})
    assert client.post(f"/api/admin/bookings/{bekor['id']}/check-in", headers=ADMIN).status_code == 409


def test_old_database_gets_new_columns(tmp_path):
    """Eski bazada (checked_in_at ustunlarisiz) server yonganda ustunlar o'zi qo'shiladi, eski bronlar saqlanadi."""
    import sqlite3
    from sqlalchemy import create_engine, inspect
    import baza_tayyorlash
    fayl = tmp_path / "eski.db"
    con = sqlite3.connect(fayl)
    con.execute("CREATE TABLE bookings (id INTEGER PRIMARY KEY, guest_name TEXT)")
    con.execute("INSERT INTO bookings (guest_name) VALUES ('Eski mehmon')")
    con.execute("CREATE TABLE reviews (id INTEGER PRIMARY KEY, comment TEXT)")
    con.commit(); con.close()
    eng = create_engine(f"sqlite:///{fayl}")
    asl = baza_tayyorlash.engine
    baza_tayyorlash.engine = eng
    try:
        baza_tayyorlash.yangi_ustunlar_qosh()
        baza_tayyorlash.yangi_ustunlar_qosh()            # ikkinchi marta — xato bermaydi
    finally:
        baza_tayyorlash.engine = asl
    ustunlar = {c["name"] for c in inspect(eng).get_columns("bookings")}
    assert {"checked_in_at", "checked_out_at"} <= ustunlar
    assert "booking_id" in {c["name"] for c in inspect(eng).get_columns("reviews")}
    with eng.connect() as c:
        assert c.exec_driver_sql("SELECT guest_name FROM bookings").scalar() == "Eski mehmon"


def test_chat_location_question_returns_map_and_directions(client):
    """Manzil so'ralsa, javobda xarita (OpenStreetMap) va Google/Yandex, "Yo'l ko'rsatish" havolalari bo'ladi."""
    import hotel_info
    for q in ("Mehmonxona qayerda joylashgan?", "Lokatsiyani yuboring", "Как добраться до отеля?", "Where is the hotel?"):
        r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()
        joy = r["location"]
        assert joy, q
        assert joy["lat"] == hotel_info.HOTEL["latitude"] and joy["embed"].startswith("https://www.openstreetmap.org/export/embed.html")
        assert [l["title"] for l in joy["links"]] == ["Google Maps", "Yandex Xaritalar", "Yo'l ko'rsatish"]
        assert all(l["url"].startswith("https://") for l in joy["links"])
    for q in ("fitnes zal qayerda?", "xona narxlari qancha?", "nonushta qayerda?"):
        r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()
        assert r["location"] is None, q
    assert "fitnes" in chat(client, "fitnes zal qayerda?")["answer"]           # "qayerda" — zal haqida javob, manzil emas


def test_cancellation_table_matches_policy_and_chat(client):
    h = client.get("/api/hotel").json()
    rows = h["cancellation"]["rows"]
    assert rows[0]["level"] == "bepul" and "24 soat" in rows[0]["when"]
    assert any("joylashgandan" in r["when"] for r in rows)
    bekor = next(p for p in h["policies"] if p["title"] == "Bekor qilish")["text"]
    assert "24 soat oldin bepul" in bekor and "1 kecha" in bekor
    a = chat(client, "bronni bekor qilsam pul qaytadimi?")["answer"]
    assert "24 soat oldin bepul" in a and "1 kecha" in a



def test_admin_guest_base_groups_bookings_and_saves_notes(client):
    """Mehmonlar bazasi: bronlar email bo'yicha yig'iladi, qidiriladi, xodim izohi saqlanadi; faqat admin uchun."""
    r = book(client, room="DBL", start=40, end=42, email="Mijoz.Baza@mail.com", guest_phone="+998 90 123 45 67")
    assert r.status_code == 200, r.text
    b1 = r.json()
    b2 = _yangi_bron(client, start=50, end=51, email="mijoz.baza@mail.com")
    assert client.get("/api/admin/guests").status_code in (401, 503)                     # kalitsiz — yopiq
    d = client.get("/api/admin/guests", params={"q": "mijoz.baza"}, headers=ADMIN).json()
    assert d["total"] == 1
    g = d["guests"][0]
    assert g["email"] == "mijoz.baza@mail.com" and g["bookings"] == 2
    assert g["total_spent"] == b1["total_price"] + b2["total_price"]
    assert g["phone"] == "+998 90 111 22 33"                                  # eng yangi brondagi telefon
    assert client.get("/api/admin/guests", params={"q": "901112233"}, headers=ADMIN).json()["total"] >= 1  # telefon bo'yicha
    assert set(g["codes"]) == {b1["code"], b2["code"]} and g["last_booking"]["code"] == b2["code"]
    assert client.get("/api/admin/guests", params={"q": b1["code"]}, headers=ADMIN).json()["total"] == 1   # kod bo'yicha
    r = client.put("/api/admin/guests/note", json={"email": "MIJOZ.BAZA@mail.com", "note": "  Kechqurun qo'ng'iroq qiling  "}, headers=ADMIN)
    assert r.status_code == 200 and r.json()["note"] == "Kechqurun qo'ng'iroq qiling"
    g = client.get("/api/admin/guests", params={"q": "kechqurun"}, headers=ADMIN).json()["guests"][0]
    assert g["note"] == "Kechqurun qo'ng'iroq qiling" and g["note_updated_at"]
    assert client.put("/api/admin/guests/note", json={"email": "yoq@mail.com", "note": "x"}, headers=ADMIN).status_code == 404
    assert client.put("/api/admin/guests/note", json={"email": "mijoz.baza@mail.com", "note": "x" * 1001}, headers=ADMIN).status_code == 422
    for b in (b1, b2):
        client.post(f"/api/bookings/{b['id']}/cancel", params={"email": b["guest_email"], "code": b["code"]})
    g = client.get("/api/admin/guests", params={"q": "mijoz.baza"}, headers=ADMIN).json()["guests"][0]
    assert g["bookings"] == 0 and g["cancelled"] == 2 and g["total_spent"] == 0


def test_guest_can_fix_name_email_and_phone(client):
    """Mehmon ism, email va telefonni tahrirlaydi; eski email bilan bron endi ochilmaydi; telefon bo'sh bo'lolmaydi."""
    b = _yangi_bron(client, start=20, end=22, email="xato-email@mail.com")
    q = {"email": b["guest_email"], "code": b["code"]}
    url = f"/api/bookings/{b['id']}"
    assert client.patch(url, params=q, json={"guest_phone": ""}).status_code == 422                     # telefonni o'chirib bo'lmaydi
    r = client.patch(url, params=q, json={"guest_name": "Ali Valiyev (tuzatildi)", "guest_email": "Togri.Email@mail.com",
                                          "guest_phone": "+998 93 555 66 77"})
    assert r.status_code == 200, r.text
    nb = r.json()
    assert nb["guest_email"] == "togri.email@mail.com" and nb["guest_phone"] == "+998 93 555 66 77"
    assert nb["guest_name"] == "Ali Valiyev (tuzatildi)"
    assert nb["check_in"] == b["check_in"] and nb["total_price"] == b["total_price"]                    # sanalar va narx o'zgarmadi
    assert client.get("/api/bookings", params=q).json() == []                                         # eski email — endi yo'q
    assert client.get("/api/bookings", params={"email": "togri.email@mail.com", "code": b["code"]}).json()[0]["id"] == b["id"]
    client.post(f"{url}/cancel", params={"email": "togri.email@mail.com", "code": b["code"]})


def test_contact_fix_allowed_after_booking_started(client):
    """Bron boshlangan bo'lsa ham (sanani o'zgartirib bo'lmaydi) emaildagi xatoni tuzatish mumkin."""
    from database import SessionLocal
    from models import Booking
    b = _yangi_bron(client, start=0, end=3, email="boshlangan@mail.com")
    with SessionLocal() as db:
        row = db.get(Booking, b["id"])
        row.check_in = row.check_in - __import__("datetime").timedelta(days=1)                        # kecha boshlangan
        db.commit()
    q = {"email": "boshlangan@mail.com", "code": b["code"]}
    assert client.patch(f"/api/bookings/{b['id']}", params=q, json={"guests": 1}).status_code == 400   # sana/mehmon — yo'q
    r = client.patch(f"/api/bookings/{b['id']}", params=q, json={"guest_email": "tuzatilgan@mail.com"})
    assert r.status_code == 200 and r.json()["guest_email"] == "tuzatilgan@mail.com"
    client.post(f"/api/bookings/{b['id']}/cancel", params={"email": "tuzatilgan@mail.com", "code": b["code"]})


def test_lost_booking_code_recovered_with_email_and_document(client):
    """Bron kodini yo'qotgan mehmon email + hujjat raqami bilan faol bronlarini topadi; bittasi noto'g'ri bo'lsa — bo'sh."""
    b = _yangi_bron(client, start=25, end=27, email="unutuvchan@mail.com")
    ok = client.post("/api/bookings/recover", json={"email": "Unutuvchan@mail.com", "doc_number": "ab 123-4567"})
    assert ok.status_code == 200 and [x["code"] for x in ok.json()] == [b["code"]]
    assert "1234567" not in ok.text                                                                   # hujjat raqami javobda to'liq chiqmaydi
    assert client.post("/api/bookings/recover", json={"email": "unutuvchan@mail.com", "doc_number": "AB7654321"}).json() == []
    assert client.post("/api/bookings/recover", json={"email": "begona@mail.com", "doc_number": "AB1234567"}).json() == []
    client.post(f"/api/bookings/{b['id']}/cancel", params={"email": b["guest_email"], "code": b["code"]})
    assert client.post("/api/bookings/recover", json={"email": "unutuvchan@mail.com", "doc_number": "AB1234567"}).json() == []   # bekor qilingan chiqmaydi


def test_ai_chat_explains_lost_booking_code(client):
    """"Kodni unutdim / QR yo'qoldi" savoliga: qurilmada saqlangan bronlar va email + hujjat bilan tiklash yo'li aytiladi."""
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    for q in ("bron kodimni unutdim", "QR kod yo'qoldi nima qilay"):
        a = ask(q)
        assert "hujjat raqami" in a and "Mening bronlarim" in a, q
    assert "email" in ask("я забыл код брони")
    assert "telefon majburiy" in ask("qanday bron qilaman")


# ---------------- Mustaqil tekshiruvdan keyingi tuzatishlar ----------------
def test_extra_bed_is_added_to_deluxe_price(client):
    """Deluxe narxiga 2 kishi kiritilgan; 3-mehmon qo'shimcha karavotda — kechasiga +15$ (Qoidalar sahifasidagi shart)."""
    dlx = next(r for r in client.get("/api/rooms").json() if r["code"] == "DLX")
    assert dlx["included_guests"] == 2 and dlx["extra_bed_price"] == 15
    ikki = book(client, "DLX", 40, 42, guests=2, email="karavot2@mail.com").json()
    uch = book(client, "DLX", 40, 42, guests=3, email="karavot3@mail.com").json()
    assert ikki["total_price"] == 2 * 95 and uch["total_price"] == 2 * (95 + 15)
    # boshqa xonalarda qo'shimcha karavot narxi yo'q (har mehmonning o'z joyi bor)
    fam = next(r for r in client.get("/api/rooms").json() if r["code"] == "FAM")
    assert fam["extra_bed_price"] == 0
    # mehmonlar soni o'zgarsa narx qayta hisoblanadi
    r = client.patch(f"/api/bookings/{ikki['id']}", params=_own(ikki), json={"guests": 3})
    assert r.status_code == 200 and r.json()["total_price"] == 2 * 110


def test_booking_after_check_in_date_cannot_be_cancelled_online(client):
    """Kirish sanasi o'tgan bronni (kelmagan mehmon) faqat resepshn hal qiladi — onlayn bekor qilinmaydi."""
    from database import SessionLocal
    from models import Booking
    b = _yangi_bron(client, start=1, end=3, email="otgan@mail.com")
    with SessionLocal() as db:
        row = db.get(Booking, b["id"])
        row.check_in, row.check_out = sozlamalar.bugun() - timedelta(days=8), sozlamalar.bugun() - timedelta(days=6)
        db.commit()
    r = client.post(f"/api/bookings/{b['id']}/cancel", params=_own(b))
    assert r.status_code == 400 and "resepshn" in r.json()["detail"].lower()
    # bugun kiradigan bronni esa bekor qilish mumkin
    bugungi = _yangi_bron(client, start=0, end=1, email="bugun@mail.com")
    assert client.post(f"/api/bookings/{bugungi['id']}/cancel", params=_own(bugungi)).status_code == 200


def test_blank_name_and_review_are_rejected(client):
    """Faqat bo'sh joydan iborat ism, muallif yoki sharh qabul qilinmaydi."""
    assert book(client, "SGL", guests=1, guest_name="   ").status_code == 422
    room = rid(client, "SGL")
    egasi = _sharh_uchun_bron(client, email="bosh@mail.com")
    assert client.post("/api/reviews", json={"room_id": room, "author": "  ", "rating": 5, "comment": "Zo'r xona", **egasi}).status_code == 422
    assert client.post("/api/reviews", json={"room_id": room, "author": "Vali", "rating": 5, "comment": "    ", **egasi}).status_code == 422


def test_marriage_certificate_and_phone_format(client):
    """Nikoh guvohnomasi: seriya + kamida 5 raqam; telefon: faqat bir juft qavs."""
    assert book(client, "DBL", 44, 45, is_couple=True, marriage_cert_number="abc").status_code == 422
    assert book(client, "DBL", 44, 45, is_couple=True, marriage_cert_number="I-TN 1234567",
                email="juft@mail.com").status_code == 200
    assert book(client, "SGL", 44, 45, guests=1, guest_phone="+998 (((((90)))))) 1234567").status_code == 422
    assert book(client, "SGL", 44, 45, guests=1, guest_phone="+998 (90) 123-45-67", email="qavs@mail.com").status_code == 200


def test_reviews_of_missing_room_and_far_calendar(client):
    assert client.get("/api/rooms/9999/reviews").status_code == 404
    room = rid(client, "DBL")
    assert client.get(f"/api/rooms/{room}/calendar", params={"start": d(400)}).status_code == 400
    assert client.get(f"/api/rooms/{room}/calendar", params={"start": d(30)}).status_code == 200


def test_client_ip_ignores_spoofed_start_of_forwarded_header():
    """Render proksisi haqiqiy IP'ni X-Forwarded-For OXIRIGA qo'shadi; boshidagi soxta IP hisobga olinmaydi."""
    from himoya import client_ip

    class So:
        def __init__(self, h):
            self.headers, self.client = h, None
    assert client_ip(So({"x-forwarded-for": "1.2.3.4, 203.0.113.9"})) == "203.0.113.9"
    assert client_ip(So({"x-forwarded-for": "203.0.113.9"})) == "203.0.113.9"


def test_ai_limit_is_global_even_with_spoofed_ip(client, monkeypatch):
    import sozlamalar
    monkeypatch.setattr(sozlamalar, "AI_GLOBAL_LIMIT", 3)
    codes = [client.post("/api/ai/recommend", json={"text": "2 kishi"}, headers={"X-Forwarded-For": f"198.51.100.{i}"}).status_code
             for i in range(5)]
    assert codes[:3] == [200] * 3 and codes[3:] == [429, 429], codes


def test_requested_amenity_rooms_come_first(client):
    """"Er-xotinmiz, jakuzili xona" — jakuzi faqat Prezident lyuksida: u birinchi chiqadi."""
    r = client.post("/api/ai/recommend", json={"text": "er-xotinmiz, jakuzili xona kerak"}).json()
    assert "jakuzi" in r["filters"]["amenities"]
    assert "jakuzi" in r["rooms"][0]["amenities"]


def test_sentiment_fallback_understands_negation():
    from ai import _sentiment_fallback
    assert _sentiment_fallback("Xona umuman tozalanmagan edi, kir choyshab", 2)[0] == "negative"
    assert _sentiment_fallback("Ajoyib emas, lekin yomon ham emas", 3)[0] == "neutral"
    assert _sentiment_fallback("Juda toza va qulay, rahmat!", 5)[0] == "positive"


def test_ai_prompt_contains_only_relevant_sections():
    """AI'ga asosiy ma'lumot har doim, batafsil bo'lim (fitnes, hujjatlar...) faqat shu mavzudagi savolda beriladi."""
    import hotel_info
    full, short = hotel_info.hotel_text(84), hotel_info.hotel_text(84, "narxi qancha?")
    assert len(short) < len(full) * 0.6
    assert "Check-in" in short and "Bekor qilish jadvali" in short
    assert "Ayollar fitnes zali" not in short and "Ayollar fitnes zali" in hotel_info.hotel_text(84, "fitnes zali bormi?")
    assert "Hujjatlar:" in hotel_info.hotel_text(84, "pasport kerakmi?")


def test_chat_fallback_answers_total_price_and_room_count(client):
    assert "220$" in _chat(client, "Deluxe 3 kishi 2 kechaga jami qancha?")
    assert "2 ta" in _chat(client, "Prezident lyuksidan nechta bor?")
    assert "15$" in _chat(client, "qo'shimcha karavot narxi qancha?")


def test_chat_fallback_facts_match_hotel_info():
    """Zaxira chat javoblaridagi vaqt, o'rin soni, narx va yosh hotel_info.py dagi bilan bir xil bo'lishi kerak
    (biri o'zgartirilib, ikkinchisi unutilsa — shu test xato beradi)."""
    import os
    import re
    import hotel_info
    manba = hotel_info.hotel_text(84)
    javoblar = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "suhbat", "mavzular.py"),
                    encoding="utf-8").read()
    for naqsh in (r"\d\d:\d\d[–-]\d\d:\d\d", r"\d+ o'rin", r"\d+\$", r"\d+ yosh"):
        farq = {x for x in re.findall(naqsh, javoblar) if x != "100$"} - set(re.findall(naqsh, manba))   # 100$ — misol so'rov
        assert not farq, f"mavzular.py da hotel_info.py da yo'q qiymat: {farq}"


def test_total_price_question_is_calculated_by_code_not_ai(client, monkeypatch):
    """Jami narx savoliga javobni AI emas, kod hisoblaydi — AI yoqilgan bo'lsa ham (AI qo'shimcha karavotni unutishi mumkin)."""
    import ai
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Jami 190 $ bo'ladi.")      # AI noto'g'ri javob bersa ham
    assert "220$" in _chat(client, "Deluxe xonada 3 kishi bo'lsak 2 kechaga jami qancha?")
    assert "220$" in _chat(client, "Deluxe uch kishi ikki kecha qancha?")
    assert "285$" in _chat(client, "Сколько стоит делюкс на 3 ночи для двух человек?")
    # boshqa savollarda AI javobi ishlatiladi, markdown belgilari olib tashlanadi
    monkeypatch.setattr(ai, "ai_chat", lambda *a, **k: "Nonushta **07:00–10:30** da.")
    r = client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": "nonushta qachon?"}]}).json()
    assert r["source"] == "ai" and "**" not in r["answer"]


def test_chat_fallback_breakfast_time_is_not_checkin_time(client):
    """"Nonushta soat nechada?" — umumiy "soat nechada" iborasi check-in javobini chiqarmasligi kerak."""
    def ask(q):
        return client.post("/api/ai/chat", json={"messages": [{"role": "user", "content": q}]}).json()["answer"]
    for q in ["Nonushta soat nechada?", "Завтрак во сколько?", "What time is breakfast?"]:
        assert "07:00" in ask(q), q
    # check-in savoli esa o'z javobini beradi
    assert "14:00" in ask("Check-in soat nechada?")
    assert "14:00" in ask("Soat nechada joylashaman?")


def test_map_on_address_page_is_ready_before_server_answers(client):
    """manzil.html dagi xarita server javobisiz darhol ochiladi va koordinatalari bazadagi (/api/hotel) bilan bir xil."""
    from pathlib import Path
    html = (Path(__file__).resolve().parents[2] / "frontend" / "manzil.html").read_text(encoding="utf-8")
    h = client.get("/api/hotel").json()
    k, u, d = h["latitude"], h["longitude"], 0.006

    def js(x):          # JavaScript sonni qanday yozsa, shunday (69.277, 41.3125)
        t = repr(x)
        return t[:-2] if t.endswith(".0") else t
    url = (f"https://www.openstreetmap.org/export/embed.html?bbox={js(u - d * 1.6)},{js(k - d)},{js(u + d * 1.6)},{js(k + d)}"
           f"&amp;layer=mapnik&amp;marker={js(k)},{js(u)}")
    assert f'id="xarita" src="{url}"' in html


def test_ai_search_reasons_are_amenity_keys_known_to_the_site(client):
    """AI qidiruv sabablaridagi qulaylik kalitlari ("ish-stoli") saytdagi QULAYLIK_NOMI lug'atida bor — kartada o'zbekcha chiqadi."""
    import re
    from pathlib import Path
    js = (Path(__file__).resolve().parents[2] / "frontend" / "js" / "xona.js").read_text(encoding="utf-8")
    lugat = js[js.index("const QULAYLIK_NOMI"):js.index("};", js.index("const QULAYLIK_NOMI"))]
    nomlar = set(re.findall(r'"?([a-z-]+)"?:\s*"', lugat))
    kalitlar = {a for r in client.get("/api/rooms").json() for a in r["amenities"]}
    assert kalitlar <= nomlar, kalitlar - nomlar
    assert "QULAYLIK_NOMI[s] || s" in js            # xona kartasidagi AI sabablari shu lug'atdan o'tadi
