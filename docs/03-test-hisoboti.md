# 3. Test hisoboti

## 3.1. Test turlari
| Tur | Nima tekshiriladi | Qanday |
|---|---|---|
| Birlik / API testlari | Backend qoidalari va API javoblari | `pytest` — `backend/tests/test_api.py` |
| Integratsion (sayt + backend) | Sayt haqiqiy brauzerda haqiqiy backend bilan: barcha sahifalar, qidiruv, bron, bronni o'zgartirish/bekor qilish, AI qidiruv, chat, galereya, menyu, admin | Playwright (Chromium), `frontend/tests/sayt_testi.js` — telefon 390px, planshet 820px, kompyuter 1440px |
| Tezlik testi | Javob vaqti va hajmi | `backend/benchmark.py` |
| Qo'lda tekshiruv | Ko'rinish, telefon, fokus | Brauzerda ko'rish (quyida jadval) |

## 3.2. Natija
| Test to'plami | Soni | O'tdi | O'tmadi |
|---|---|---|---|
| `pytest` (backend) | 126 | 126 | 0 |
| Sayt testi haqiqiy brauzerda (sayt_testi.js: 3 asosiy o'lcham + 320px telefon va 1366px noutbuk) | 189 | 189 | 0 |

Ishga tushirish:
- Backend testlari: `cd backend && pip install -r requirements-dev.txt && pytest -v`
- Sayt testi (backend va sayt lokal ishlab turishi kerak): `cd frontend/tests && npm install playwright && npx playwright install chromium && node sayt_testi.js`

## 3.3. Talablar va testlar bog'liqligi
| Talab | Tekshiruvchi test |
|---|---|
| FR-01 | `test_rooms_list_sorted_by_price`, `test_rooms_have_rating_from_seed_reviews` |
| FR-02 | `test_rooms_filter_by_guests`, `test_availability_flag_updates` |
| FR-03 | `test_ai_recommend_family_first`, `test_ai_keyword_not_matched_inside_word`, `test_ai_recommend_skips_fully_booked_type` |
| FR-04 | `test_booking_success_and_price` |
| FR-05 | `test_quantity_limits_overlapping_bookings`, `test_back_to_back_booking_allowed`, `test_remaining_and_availability_flag` |
| FR-12 | `test_hotel_profile`, `test_suited_for_filter`, `test_ai_detects_audience`, `test_ai_chat_documents_and_parking`, `test_chat_*` (suhbat sifati: til, kontekst, tavsiya, maxfiylik) + saytdagi "Kimlar uchun", hujjatlar, joylashuv tekshiruvlari |
| FR-06 | `test_booking_validation` (o'tgan sana, 0 kecha, sig'im, 30 kecha, 1 yil, email) |
| FR-07 | `test_my_bookings_email_is_case_insensitive`, `test_my_bookings_need_email_and_booking_code`, `test_cancel_frees_room_and_checks_owner`, `test_update_booking_dates_guests_phone_and_price`, `test_update_booking_ignores_own_dates_when_checking_availability`, `test_update_booking_rules_and_owner_check`, `test_update_booking_change_room_type` |
| FR-08 | `test_review_sentiment`, `test_review_validation` |
| FR-09 | `test_ai_chat_fallback`, `test_chat_language_switch_command`, `test_chat_many_languages_in_fallback_mode` |
| FR-10 | `test_admin_requires_key`, `test_admin_stats_numbers` |
| FR-11 | `test_ai_chat_fallback`, `test_review_sentiment` (token yo'q holatda ishlaydi) |
| FR-13 | `test_booking_requires_identity_document`, `test_document_number_format_by_type`, `test_phone_number_format`, `test_couple_needs_marriage_certificate` + saytda guvohnoma maydoni tekshiruvi |
| FR-14 | `test_floors_are_separated_by_guest_type`, `test_rooms_have_multiple_photos`, `test_hotel_gallery_welcome_and_balcony`, `test_distances_computed_from_coordinates`, `test_chat_family_floor_and_location` |
| NFR-02 | `test_response_time_header_and_gzip` |
| NFR-08 | `test_rate_limit_blocks_too_many_requests` (429), `test_weak_admin_key_is_disabled_on_internet_server`, `test_default_admin_key_works_only_locally`, `test_my_bookings_need_email_and_booking_code`, `test_env_file_token_is_loaded_before_ai_module` |
| NFR-10 | `test_parallel_bookings_never_exceed_room_quantity` |
| Bandlik kalendari | `test_room_calendar_shows_free_rooms_per_night` + saytda kalendar bosish va "N ta bo'sh" xabari (`sayt_testi.js`) |
| Bitta mehmon cheklovi | `test_one_guest_max_rooms_for_same_dates`, `test_one_guest_max_active_bookings`, `test_update_booking_respects_guest_limit`, `test_chat_explains_room_limit_per_guest` |

## 3.4. Test va kod ko'rib chiqish paytida topilgan, tuzatilgan xatolar
| # | Xato | Sabab | Tuzatish |
|---|---|---|---|
| 1 | "100$ **gacha** xona" so'rovida "konditsioner" qulayligi noto'g'ri tanlanardi | Kalit so'z `ac` so'zning o'rtasidan ham mos kelardi ("g**ac**ha") | Kalit so'z faqat so'z boshidan mos keladigan qilindi; himoya uchun `test_ai_keyword_not_matched_inside_word` yozildi |
| 2 | "Chiqish vaqti" savoliga salom bilan javob berilishi mumkin edi (kod ko'rib chiqishda topildi) | `hi` kalit so'zi "c**hi**qish" ichidan topilardi | Xuddi shu tuzatish; `test_ai_chat_fallback` shuni tekshiradi |
| 3 | Bron qilingach xonalar ro'yxati o'zi qayta yuklanib, AI natijalari yo'qolardi | Bron/bekor qilishdan keyin avtomatik yangilash | Avtomatik yangilash olib tashlandi |
| 4 | Ro'yxat sekin ishlardi (150 xonada 168 ms) | Har xona uchun alohida so'rov (N+1) | Bitta so'rovga birlashtirildi — 4-hisobotga qarang |
| 5 | Eski model: har xona turi faqat bitta bron qabul qilardi (real mehmonxonada bir turdan o'nlab xona bor) | Xona turi va xona soni ajratilmagan edi | `quantity` maydoni va `peak_occupancy` — har kecha band xonalar soni sig'imdan oshmasin |
| 6 | Eski `hotel.db` yangi ustunlarsiz qolsa, server tushunarsiz xato berardi | Jadval avtomatik o'zgarmaydi | Ishga tushishda tekshiruv va aniq xabar: `hotel.db` ni o'chiring |
| 7 | AI chat 87 savollik sinovda: «qanday xizmatlar bor?», «nega aynan sizning mehmonxona?» javobsiz qolardi; «bitkoin narxi» xona narxlarini ko'rsatardi; ru/en manzil javobi o'zbekcha chiqardi | Kalit so'zlar yetarli emas edi | «services» mavzusi, kengaytirilgan «why», begona mavzu (kripto, kurs, oltin) himoyasi, ru/en manzil matni; `test_chat_services_why_location_and_offtopic_prices` |
| 8 | «Salom, wifi bormi?» faqat salom bilan javob berardi; «narhi kancha» (imlo xatosi) tushunilmasdi | Salomlashish ball bo'yicha ustun kelardi | Aniq savol bor bo'lsa, u ustun; imlo variantlari qo'shildi |
| 9 | AI qidiruv ru/en matnni («для семьи из 4 человек», «room for 2 under 100$») va «bitta kishi»ni tushunmasdi; sana teskari bo'lsa jim ishlardi; sharhda «yaxshi emas» ijobiy hisoblanardi | Zaxira tahlilchi faqat o'zbekcha edi; inkor hisobga olinmagan | Ru/en so'zlar, so'z bilan yozilgan sonlar, 400 xato, inkorni hisobga olish; 3 ta yangi test |
| 10 | Telefon va hujjat raqamiga istalgan matn yozib bron qilish mumkin edi (masalan «123» yoki «abc») | Faqat uzunlik tekshirilardi | Hujjat turiga qarab shakl tekshiruvi (server + sayt), harflar avtomatik katta qilinadi; `test_document_number_format_by_type`, `test_phone_number_format` |
| 11 | Faqat emailni bilgan begona odam boshqaning bronlarini ko'rib, bekor qila olardi; `.env` dagi `HF_TOKEN` hech qachon o'qilmasdi; `admin123` internetda ham ishlardi | Himoya yetarli emas edi, `load_dotenv()` kech chaqirilardi | Email + bron kodi talab qilindi, `.env` oldin yuklanadi, internetda oson admin paroli o'chiriladi |
| 12 | Ikki kishi bir vaqtda bosganda oxirgi xona ikki marta bron bo'lishi mumkin edi; AI'ga cheksiz so'rov yuborish mumkin edi | Tekshirish va saqlash alohida qadamlar edi; tezlik chegarasi yo'q edi | Qulf (`threading.Lock` + `FOR UPDATE`) va IP bo'yicha 429 chegarasi; `test_parallel_bookings_never_exceed_room_quantity`, `test_rate_limit_blocks_too_many_requests` |

| 13 | Saytdagi barcha suratlar bo'sh fayl (0 bayt) bo'lib, ko'rinmay qolgan edi | Loyiha ajratilganda suratlar to'liq nusxalanmagan | 60 ta asl surat tiklandi; `sayt_testi.js` har sahifada yuklanmagan fayl va xatolarni tekshiradi |
| 14 | Kompyuterda xona oynasidagi asosiy surat butun oynani egallardi | Grid ustuni rasmning asl kengligiga (1200px) cho'zilardi | `minmax(0, 2fr)` va kichik rasmlar qatorni cho'zmaydigan qilindi |
| 15 | Yashirin bo'lishi kerak bo'lgan AI natija qutisi bo'sh chiziq bo'lib ko'rinardi | CSS `display` qoidasi `hidden` atributini bekor qilardi | `[hidden] { display: none !important }` umumiy qoidasi |
| 16 | Telefonda sana maydonlari qidiruv kartasidan chiqib ketar, chat tugmasi "Topish" tugmasini yopardi | Maydonlarning eng kichik kengligi, tugma joylashuvi | `min-width: 0`; telefonda chat tugmasi yumaloq belgi, bosh sahifada pastga tushganda chiqadi |
| 17 | Deluxe'da 3-mehmon uchun qo'shimcha karavot (15$/kecha) Qoidalarda yozilgan, lekin narxga qo'shilmasdi | `calc_total` faqat kecha × narx hisoblardi | Narxga kiritilgan mehmonlar soni (`INCLUDED_GUESTS`) va qo'shimcha karavot hisobga olindi, sayt ham shunday ko'rsatadi; `test_extra_bed_is_added_to_deluxe_price` |
| 18 | Kirish sanasi o'tib ketgan (mehmon kelmagan) bronni onlayn bekor qilish mumkin edi | Faqat "joylashgan" holati tekshirilardi | Kirish kuni o'tgan bron resepshn orqali hal qilinadi; `test_booking_after_check_in_date_cannot_be_cancelled_online` |
| 19 | "   " (faqat bo'sh joy) ism yoki sharh qabul qilinardi; nikoh guvohnomasiga "abc" yozish mumkin edi | Uzunlik bo'sh joylar bilan sanalardi; guvohnoma formati tekshirilmasdi | Matnlar tozalanib tekshiriladi; guvohnoma: kamida 5 raqam; telefonda faqat bir juft qavs; `test_blank_name_and_review_are_rejected`, `test_marriage_certificate_and_phone_format` |
| 20 | Tezlik chegarasini `X-Forwarded-For` sarlavhasini soxtalashtirib chetlab o'tish mumkin edi | IP sarlavhaning birinchi (foydalanuvchi yozadigan) qismidan olinardi | Render qo'shadigan oxirgi IP olinadi; AI, bron va sharh uchun umumiy chegara qo'shildi; `test_ai_limit_is_global_even_with_spoofed_ip` |
| 21 | Jonli saytda ketma-ket savollarda AI tez-tez zaxira rejimga tushardi | AI'ga har savolda ~15 600 belgilik ma'lumot yuborilardi, bepul tarifning daqiqalik token chegarasi (8 000) tez tugardi | Asosiy ma'lumot + savolga tegishli bo'limlar yuboriladi (~40% qisqa); xato bergan model o'rniga keyingisi sinaladi; `test_ai_prompt_contains_only_relevant_sections` |
| 22 | "Jakuzili xona" so'rovida jakuzili xona birinchi chiqmasdi; "tozalanmagan" sharhi neytral deb baholanardi | Qulaylik ball tizimida kam og'irlikka ega edi; "toza" so'zi "tozalanmagan" ichida topilardi | So'ralgan qulaylikli xonalar birinchi; o'zbekcha inkor qo'shimchasi (-ma-) va "yomon emas" tushuniladi; `test_requested_amenity_rooms_come_first`, `test_sentiment_fallback_understands_negation` |
| 23 | Bosh sahifada "Mehmonlar eng ko'p tanlagan xonalar" deyilgan, lekin xonalar baho bo'yicha saralanardi | Sarlavha funksiyaga mos emas edi | Sarlavha "eng yuqori baholagan" qilindi |
| 24 | Bron qurilmada mehmondan so'ramasdan saqlanardi | Saqlash shartsiz edi | "Shu qurilmada eslab qolish" belgisi bilan (umumiy kompyuterda olib tashlash mumkin) |
| 25 | Brauzer testi suratlar fayli butunligini tekshirmasdi | — | Har sahifadagi suratlar fayli tekshiriladi |
| 26 | Jonli sinovda AI "Deluxe, 3 kishi, 2 kecha" savoliga qo'shimcha karavotni unutib 190$ dedi (to'g'risi 220$); javobda `**` belgilari chiqardi | Til modeli arifmetikada adashishi mumkin | Jami narx savolini kod hisoblaydi (`exact_total`), AI javobidan markdown belgilari olib tashlanadi; `test_total_price_question_is_calculated_by_code_not_ai` |
| 27 | Mehmonlar CSV fayli Excelda ustunlarga bo'linmasdi, hamma ma'lumot bitta katakka tushardi | CSV'da ustun ajratgichi (";" yoki ",") kompyuter tiliga bog'liq | CSV o'rniga haqiqiy Excel (.xlsx) fayl yaratiladi (`js/umumiy/xlsx.js`): ustunlar, rangli sarlavha, qotirilgan qator, filtr; brauzer testi faylni tekshiradi |
| 28 | Zaxira chatda "Nonushta soat nechada?" deb so'ralganda check-in vaqti aytilardi | "soat nechada" va "во сколько" umumiy vaqt iboralari check-in mavzusiga ball berardi | Savolda check-in/check-out so'zi bo'lmasa, aniq mavzu (nonushta, restoran) ustun; `test_chat_fallback_breakfast_time_is_not_checkin_time` |
| 29 | Telefonda chat tugmasidagi belgi doira markazida emas, chapga surilgan edi | `justify-content` yozilmagan edi | `justify-content: center`; brauzer testi belgining markazda turishini o'lchaydi |
| 30 | Telefonda sahifa oxiridagi matnni ↑ va chat tugmalari to'sib qo'yardi | Footerning pastki bo'shlig'ini telefondagi `.wrap` qoidasi bekor qilardi (0px) | `.pastki .pastki-izoh { padding-bottom: 88px }`; test tugmalar matnga tegmasligini tekshiradi |
| 31 | 320px telefonda «Qoidalar» sahifasi yon tomonga 16px toshardi; admin paneldagi mehmon kartalari ham | `minmax(320px, 1fr)` ekrandan keng edi | `minmax(min(320px, 100%), 1fr)`; 320px va 1366px da 11 sahifa tekshiriladi |
| 32 | 380px dan tor telefonda «Bron qilish» tugmasi butunlay yo'qolardi | Joy yetmagani uchun yashirilgan, menyuga qo'shilmagan edi | 341–380px da ixcham tugma, 320–340px da menyu ichida |
| 33 | AI qidiruvdan keyin kartada «ish-stoli» kabi texnik so'z chiqardi; «Kimlar uchun?» tanlovi yonib qolardi | Sabablar lug'atdan o'tkazilmasdi; tanlov tozalanmasdi | `QULAYLIK_NOMI` orqali o'zbekcha; AI qidiruvda tanlov tozalanadi; pytest + brauzer testi |
| 34 | Manzil sahifasida xarita server uyg'onguncha bo'sh turardi | Xarita manzili faqat `/api/hotel` javobidan keyin qo'yilardi | Xarita `manzil.html` da tayyor; koordinatalar bazadagi bilan bir xilligini pytest tekshiradi |
| 35 | Telefonda klaviatura ochilganda chat sarlavhasi (× tugmasi) ekrandan chiqib ketishi mumkin edi | Oyna pastdan mahkamlangan, klaviatura balandligi hisobga olinmasdi | Oyna `visualViewport` bo'yicha ko'rinib turgan qismga moslashadi |
| 36 | Deluxe xona suratida chet eldagi arena yozuvi ko'rinardi; «Kutib olish» suratlari kichraytirilmasdi; ertalab 07:00 da birinchi mehmon server uyg'onishini kutardi | Surat tanlovi; `kichikSurat()` ishlatilmagan; uyg'otish 07:00 da boshlanardi | Surat yozuvsiz qismigacha kesildi; suratlar `?w=960`; uyg'otish 06:40 dan |
| 37 | Toshkentda 00:00–05:00 orasida server sanani bir kun orqada hisoblardi («bugun keladiganlar», o'tgan sanaga bron) | Render serveri UTC da, kod `date.today()` ishlatardi | Hamma sana qoidalari `sozlamalar.bugun()` (Toshkent, UTC+5) dan; pytest kodda `date.today()` qolmaganini tekshiradi |
| 38 | Istalgan odam istalgan xonaga sharh yoza olardi (soxta sharh xavfi) | `POST /api/reviews` hech qanday tasdiq so'ramasdi | Sharh faqat shu xonada bron qilgan mehmondan: bron emaili + kodi; bekor qilingan bron bilan yozib bo'lmaydi; bitta bronga bitta sharh (`reviews.booking_id`) (pytest) |

## 3.5. Qo'lda tekshiruv ro'yxati (himoya oldidan ko'rib chiqing)
| Tekshiruv | Natija |
|---|---|
| Telefon o'lchamida (brauzerda F12 → telefon ko'rinishi) sayt to'g'ri ko'rinadi | ☐ |
| Tab tugmasi bilan hamma tugmaga o'tish mumkin, fokus ramkasi ko'rinadi | ☐ |
| Esc tugmasi chatni yopadi | ☐ |
| Bepul server uyg'onayotganda "Server uyg'onmoqda" xabari chiqadi | ☐ |
| Groq kaliti qo'yilganda `/api/health` da `ai_enabled: true` chiqadi | ☐ |

## 3.6. Hali sinalmagan narsalar (halol aytiladi)
- Ko'rinish haqiqiy Chromium'da 3 o'lchamda (390, 820, 1440 px) skrinshot bilan ko'rib chiqildi: rasmlar yuklanadi, gorizontal aylanish yo'q. Safari/Firefox'da qo'lda sinalmagan, lekin CSS avtomatik moslik tekshiruvidan o'tkazildi (doiuse: Safari/iOS 15.4+, Firefox 102+, Samsung Internet 18+, Chrome/Edge 100+): jiddiy muammo yo'q; eski Android brauzerlari uchun `dvh` oldidan `vh` zaxira qiymati qo'shildi. Qolgan farqlar faqat bezak (iOS'da matn maydonini cho'zish, aylantirish chizig'i rangi).
- Avtomatik testlar haqiqiy AI'siz (zaxira rejimda) o'tadi — tashqi xizmatga bog'liq bo'lmasligi uchun. Haqiqiy Groq modeli jonli saytda qo'lda sinalgan.
- Jonli saytda (Netlify + Render + Neon) qo'lda sinaldi: xonalar, bron, bekor qilish, chat; avtomatik test lokal nusxada ishlatiladi (jonli bazaga sinov bronlari yozilmasligi uchun).

