/* xona.js — xona kartasi va xona oynasi (suratlar, ma'lumot, BRON QILISH formasi, sharhlar).
   Uch sahifada ishlatiladi: bosh sahifa (mashhur xonalar), Xonalar sahifasi va (havola orqali) Bino sahifasi.
   Tuzilishi: 1) nomlar va xona kartasi  2) xona oynasi  3) bandlik kalendari (qaysi kunlari bo'sh/band)
              4) bron formasi: tekshiruv, narx, bo'shlik, yuborish  5) sharhlar */

/* ============ 1) Nomlar va xona kartasi ============ */
const QULAYLIK_NOMI = {
  wifi: "Wi-Fi", tv: "Televizor", konditsioner: "Konditsioner", balkon: "Balkon", jakuzi: "Jakuzi", minibar: "Minibar",
  nonushta: "Nonushta", sejf: "Seyf", manzara: "Shahar manzarasi", choynak: "Choynak", fen: "Fen", xalat: "Xalat",
  "ish-stoli": "Ish stoli", "kofe-mashina": "Kofe mashina", "divan-karavot": "Divan-karavot",
  "bolalar-beshigi": "Bolalar beshigi", "moslashgan-hammom": "Moslashgan hammom",
};
const TUR_NOMI = { standard: "Standart", deluxe: "Deluxe", family: "Oilaviy", suite: "Suite (lyuks)" };
const KAYFIYAT = { positive: "Ijobiy", neutral: "Neytral", negative: "Salbiy" };

// Xona bo'shligi belgisi: sana tanlanganda backend "remaining" (qolgan xonalar soni) qaytaradi
function bandlikBelgisi(x) {
  if (x.remaining === null || x.remaining === undefined) return "";
  if (x.remaining === 0) return '<span class="xona-holat band">Bu sanalarda band</span>';
  if (x.remaining <= 3) return `<span class="xona-holat oz">Faqat ${x.remaining} ta qoldi</span>`;
  return `<span class="xona-holat bosh">${x.remaining} ta bo'sh</span>`;
}

function xonaKarta(x) {
  const baho = x.avg_rating
    ? `<span class="xona-baho">${ikon("yulduz")} ${x.avg_rating}<span class="yashirin"> baho, </span><span class="izoh">(${x.review_count})</span></span>`
    : '<span class="izoh">Hali baho yo\'q</span>';
  const sabablar = (x.match_reasons || []).slice(0, 3).map((s) => `<span class="chip">${esc(QULAYLIK_NOMI[s] || s)}</span>`).join("");   // "ish-stoli" -> "Ish stoli"
  return `
    <article class="xona ${x.remaining === 0 ? "band-xona" : ""}">
      <div class="xona-surat">
        ${x.image_url ? `<img src="${esc(kichikSurat(x.image_url))}" alt="${esc(x.name)} — xona fotosurati" width="800" height="600" loading="lazy">` : ""}
        ${bandlikBelgisi(x)}
      </div>
      <div class="xona-tana">
        <h3><a href="xonalar.html?xona=${x.id}" data-xona="${x.id}">${esc(x.name)}</a></h3>
        <ul class="xona-xossa">
          <li>${ikon("users")} ${x.capacity} kishigacha</li>
          <li>${ikon("maydon")} ${x.size_m2} m²</li>
          <li>${ikon("qavat")} ${esc(x.floors)}-qavat</li>
        </ul>
        ${sabablar ? `<div class="xona-sabab">${sabablar}</div>` : ""}
        <div class="xona-past">
          <span class="narx">$${x.price_per_night} <small>/ kecha</small></span>
          ${baho}
        </div>
      </div>
    </article>`;
}

function skeletlar(soni) {
  return Array.from({ length: soni }, () => '<div class="skelet" aria-hidden="true"></div>').join("");
}

// Ro'yxatdagi kartani bosganda sahifadan chiqmasdan oyna ochiladi (havola faqat JavaScript o'chiq bo'lsa ishlaydi)
function kartalarniUla(konteyner, olXona) {
  konteyner.addEventListener("click", (e) => {
    const a = e.target.closest("[data-xona]");
    if (!a) return;
    const xona = olXona(Number(a.dataset.xona));
    if (!xona) return;              // ma'lumot hali kelmagan bo'lsa — oddiy havola: xonalar.html?xona=... ochiladi
    e.preventDefault();
    xonaOynasi(xona);
  });
}

/* ============ 2) Xona oynasi ============ */
let joriySanalar = { kirish: "", chiqish: "", mehmon: 2 };   // Xonalar sahifasi qidiruvdagi sanalarni shu yerga yozadi

function oynaElementi() {
  let dlg = $("xonaOynasi");
  if (dlg) return dlg;
  dlg = document.createElement("dialog");
  dlg.id = "xonaOynasi";
  dlg.className = "oyna";
  dlg.setAttribute("aria-labelledby", "oynaSarlavha");
  dlg.innerHTML = '<button class="oyna-yopish" type="button" aria-label="Yopish">&times;</button><div id="oynaIchi"></div>';
  document.body.appendChild(dlg);
  dlg.querySelector(".oyna-yopish").addEventListener("click", () => dlg.close());
  dlg.addEventListener("click", (e) => { if (e.target === dlg) dlg.close(); });       // tashqi qorong'i qismni bosganda yopiladi
  dlg.addEventListener("close", () => {
    // Manzil satridan ?xona=... ni olib tashlaymiz (ortga qaytish to'g'ri ishlashi uchun)
    const url = new URL(location.href);
    if (url.searchParams.has("xona")) { url.searchParams.delete("xona"); history.replaceState(null, "", url); }
  });
  return dlg;
}

async function xonaOynasi(x) {
  const dlg = oynaElementi();
  const suratlar = (x.images && x.images.length) ? x.images : (x.image_url ? [{ src: x.image_url, caption: x.name }] : []);
  const h = await mehmonxona().catch(() => ({}));
  const kimUchun = (x.suited_for || []).map((k) => (h.audiences || []).find((a) => a.key === k)?.title || k);
  const bugun = isoSana(new Date());
  const kirish = joriySanalar.kirish || isoSana(kunQosh(new Date(), 1));
  const chiqish = joriySanalar.chiqish || isoSana(kunQosh(new Date(), 3));

  $("oynaIchi").innerHTML = `
    ${suratlar.length ? `
    <div class="oyna-galereya">
      <figure class="oyna-asosiy"><img id="oynaSurat" src="${esc(suratlar[0].src)}" alt="${esc(suratlar[0].caption)}" width="1200" height="750"><figcaption id="oynaSuratIzoh">${esc(suratlar[0].caption)}</figcaption></figure>
      ${suratlar.length > 1 ? `<div class="oyna-kichik" id="oynaKichik" role="group" aria-label="Xona suratlari">${suratlar.map((s, i) =>
        `<button type="button" data-i="${i}" aria-pressed="${i === 0}" aria-label="${esc(s.caption)}"><img src="${esc(kichikSurat(s.src, 240))}" alt="${esc(s.caption)}"></button>`).join("")}</div>` : ""}
    </div>` : ""}
    <div class="oyna-ichi">
      <div>
        <h2 id="oynaSarlavha">${esc(x.name)} <span class="xona-kod">${esc(x.code)}</span></h2>
        <p class="narx">$${x.price_per_night} <small>/ kecha, nonushta bilan</small></p>
        <button class="btn btn-zar oyna-bron-tugma" type="button" id="formagaOtish">Bron qilish</button>
        <p>${esc(x.description)}</p>
        <ul class="malumot-royxat">
          <li>${ikon("maydon")}<span><b>${x.size_m2} m²</b> maydon</span></li>
          <li>${ikon("users")}<span>${x.capacity} kishigacha</span></li>
          <li>${ikon("karavot")}<span>${esc(x.bed_type)}</span></li>
          <li>${ikon("korinish")}<span>${esc(x.view)}</span></li>
          <li>${ikon("qavat")}<span>${esc(x.floors)}-qavat</span></li>
          <li>${ikon("xona")}<span>Jami ${x.quantity} ta shunday xona</span></li>
        </ul>
        ${kimUchun.length ? `<div class="oyna-bolim"><h3>Kimlar uchun</h3><div class="chiplar">${kimUchun.map((k) => `<span class="chip">${esc(k)}</span>`).join("")}</div></div>` : ""}
        <div class="oyna-bolim"><h3>Xonada</h3><div class="chiplar">${x.amenities.map((a) => `<span class="chip">${esc(QULAYLIK_NOMI[a] || a)}</span>`).join("")}</div></div>
        <div class="oyna-bolim" id="oxshashBolim" hidden>
          <h3>O'xshash xonalar</h3>
          <div class="oxshash" id="oxshash"></div>
        </div>
        <div class="oyna-bolim">
          <h3>Mehmonlar sharhlari</h3>
          <div id="sharhlar"><p class="izoh">Yuklanmoqda...</p></div>
          <details class="sharh-qoldirish">
            <summary>Sharh qoldirish</summary>
            <form class="sharh-forma" id="sharhForma">
              <p class="izoh toliq">Sharhni shu xonada bron qilgan mehmon yozadi: bron emaili va kodi kerak.</p>
              <label>Bron emaili <input name="email" type="email" required maxlength="120" autocomplete="email"></label>
              <label>Bron kodi <input name="code" required maxlength="20" placeholder="SR-2026-00001" autocapitalize="characters"></label>
              <label>Ismingiz <input name="author" required minlength="2" maxlength="100" autocomplete="name"></label>
              <label>Baho
                <select name="rating"><option value="5">5 — A'lo</option><option value="4">4 — Yaxshi</option><option value="3">3 — O'rtacha</option><option value="2">2 — Yomon</option><option value="1">1 — Juda yomon</option></select>
              </label>
              <label class="toliq">Sharh <textarea name="comment" rows="3" required minlength="3" maxlength="1000"></textarea></label>
              <p class="xabar toliq" id="sharhXabar" hidden></p>
              <button class="btn btn-oddiy toliq" type="submit">Sharhni yuborish</button>
            </form>
          </details>
        </div>
      </div>

      <form class="bron-forma" id="bronForma" novalidate>
        <h3>Bron qilish</h3>
        <p class="oquv-eslatma toliq"><b>O'quv loyihasi:</b> bron haqiqiy emas, to'lov olinmaydi. Haqiqiy pasport raqamingizni yozmang — namunaviy raqam (masalan AB1234567) yetarli.</p>
        <div class="kalendar" id="kalendar">
          <div class="kalendar-bosh">
            <button type="button" id="oyOldingi" aria-label="Oldingi oy">&#8249;</button>
            <b id="oyNomi" aria-live="polite"></b>
            <button type="button" id="oyKeyingi" aria-label="Keyingi oy">&#8250;</button>
          </div>
          <div class="kalendar-hafta" aria-hidden="true"><span>Du</span><span>Se</span><span>Ch</span><span>Pa</span><span>Ju</span><span>Sh</span><span>Ya</span></div>
          <div class="kalendar-tor" id="kalendarTor"><p class="izoh">Bandlik yuklanmoqda...</p></div>
          <p class="kalendar-izoh"><span><i class="bosh"></i>Bo'sh</span><span><i class="oz"></i>Oz qoldi</span><span><i class="band"></i>Band</span><span><i class="tanlangan"></i>Siz tanlagan</span></p>
          <p class="izoh kalendar-yordam">Kirish kunini, so'ng chiqish kunini bosing.</p>
        </div>
        <label>Kirish <input name="check_in" type="date" required min="${bugun}" value="${kirish}"></label>
        <label>Chiqish <input name="check_out" type="date" required min="${bugun}" value="${chiqish}"></label>
        <label>Ism familiya <input name="guest_name" required minlength="2" maxlength="100" autocomplete="name" placeholder="Ali Valiyev"></label>
        <label>Mehmonlar soni <input name="guests" type="number" min="1" max="${x.capacity}" value="${Math.min(joriySanalar.mehmon || 2, x.capacity)}" required></label>
        <label>Email <input name="guest_email" type="email" required autocomplete="email" placeholder="ali@mail.com"></label>
        <label>Telefon <input name="guest_phone" type="tel" inputmode="tel" required maxlength="30" autocomplete="tel" placeholder="+998 90 123 45 67"></label>
        <fieldset>
          <legend>Shaxsni tasdiqlovchi hujjat</legend>
          <label>Hujjat turi
            <select name="doc_type" required>
              <option value="passport">Pasport (O'zbekiston)</option>
              <option value="id_card">ID-karta</option>
              <option value="foreign_passport">Xalqaro / chet el pasporti</option>
            </select>
          </label>
          <label>Hujjat raqami <input name="doc_number" required minlength="5" maxlength="20" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="AB1234567"></label>
          <label class="belgi toliq"><input type="checkbox" name="is_couple"> Biz er-xotinmiz (bir xonada juftlik sifatida)</label>
          <label class="toliq" id="guvohnomaQuti" hidden>Nikoh guvohnomasi raqami <input name="marriage_cert_number" minlength="5" maxlength="30" placeholder="I-TN 1234567" autocomplete="off"></label>
          <p class="izoh toliq">Hujjat raqami faqat ro'yxatdan o'tkazish uchun saqlanadi. Joylashishda asl hujjat ko'rsatiladi.</p>
        </fieldset>
        <label class="belgi toliq"><input type="checkbox" name="eslab_qol" checked> Bronimni, ism, email va telefonimni shu qurilmada eslab qol (bron kodi yo'qolmaydi; hujjat raqami saqlanmaydi). Umumiy kompyuterda belgini olib tashlang</label>
        <p class="xabar toliq" id="bandlikXabar" aria-live="polite" hidden></p>
        <div class="jami toliq"><span id="kechaMatn"></span><strong id="jamiMatn"></strong></div>
        <p class="izoh toliq">Check-in ${esc(h.check_in || "14:00")} dan, check-out ${esc(h.check_out || "12:00")} gacha. To'lov joylashishda. Kirishdan 24 soat oldin bepul bekor qilish mumkin.
          Bitta mehmon bir xil sanalarga ko'pi bilan ${h.booking_limits?.same_dates ?? 3} ta xona bron qila oladi (guruh uchun — resepshn orqali).</p>
        <div class="xabar toliq" id="bronXabar" role="alert" hidden></div>
        <button class="btn btn-zar toliq" type="submit">Bron qilish</button>
      </form>
    </div>`;

  // Suratlarni almashtirish
  $("oynaKichik")?.addEventListener("click", (e) => {
    const b = e.target.closest("[data-i]");
    if (!b) return;
    const s = suratlar[Number(b.dataset.i)];
    $("oynaSurat").src = s.src;
    $("oynaSurat").alt = s.caption;
    $("oynaSuratIzoh").textContent = s.caption;
    $("oynaKichik").querySelectorAll("button").forEach((t) => t.setAttribute("aria-pressed", String(t === b)));
  });

  // Telefonda forma pastda turadi: tugma formaga olib tushadi
  $("formagaOtish").addEventListener("click", () => {
    $("bronForma").scrollIntoView({ behavior: "smooth", block: "start" });
    $("bronForma").elements.guest_name.focus({ preventScroll: true });
  });
  bronFormasiniUla($("bronForma"), x);
  kalendarniUla($("bronForma"), x);
  sharhlarniYukla(x.id);
  oxshashXonalar(x);
  $("sharhForma").addEventListener("submit", (e) => sharhYubor(e, x.id));
  // Shu qurilmada shu xonaga qilingan bron bo'lsa, email va kod o'zi yoziladi
  const ozBron = qurilmaBronlari().find((b) => b.xona === x.name && b.holat !== "cancelled");
  if (ozBron) { const sf = $("sharhForma"); sf.elements.email.value = ozBron.email; sf.elements.code.value = ozBron.kod; }

  // Manzil satriga ?xona=ID yoziladi: havolani nusxalab yuborish mumkin
  const url = new URL(location.href);
  if (url.pathname.endsWith("xonalar.html") && url.searchParams.get("xona") !== String(x.id)) {
    url.searchParams.set("xona", x.id);
    history.replaceState(null, "", url);
  }
  if (!dlg.open) dlg.showModal();
  dlg.scrollTop = 0;
}

/* ============ 3) Bandlik kalendari ============ */
// GET /api/rooms/{id}/calendar -> har kecha nechta xona bo'sh. Kun bosilsa: 1-bosish — kirish, 2-bosish — chiqish.
const OY_NOMI = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "Iyun", "Iyul", "Avgust", "Sentabr", "Oktabr", "Noyabr", "Dekabr"];

async function kalendarniUla(forma, x) {
  const f = forma.elements;
  const bosh = {};                                         // { "2026-11-03": 5 } — shu kecha nechta xona bo'sh
  let oy = new Date(f.check_in.value + "T00:00");           // ko'rsatilayotgan oy
  let tanlash = "kirish";                                   // keyingi bosish nimani tanlaydi
  const bugun = isoSana(new Date());
  let oxirgiKun = bugun;
  const ozChegara = Math.max(1, Math.ceil(x.quantity / 4));  // "oz qoldi": xonalarning chorak qismi yoki 1 ta qolganda

  function chiz() {
    const yil = oy.getFullYear(), m = oy.getMonth();
    $("oyNomi").textContent = `${OY_NOMI[m]} ${yil}`;
    const birinchi = new Date(yil, m, 1), kunlar = new Date(yil, m + 1, 0).getDate();
    const boshJoy = (birinchi.getDay() + 6) % 7;            // hafta dushanbadan boshlanadi
    const kirish = f.check_in.value, chiqish = f.check_out.value;
    let html = "<span></span>".repeat(boshJoy);
    for (let k = 1; k <= kunlar; k++) {
      const sana = isoSana(new Date(yil, m, k));
      const soni = bosh[sana];
      let cls = "kun", izoh;
      if (sana < bugun) { cls += " otgan"; izoh = "o'tgan kun"; }
      else if (soni === undefined) { cls += " noma"; izoh = "ma'lumot yo'q"; }
      else if (soni === 0) { cls += " band"; izoh = "band"; }
      else { cls += soni <= ozChegara ? " oz" : " bosh"; izoh = `${soni} ta bo'sh`; }
      if (sana === kirish || sana === chiqish) cls += " tanlangan";
      else if (kirish && chiqish && sana > kirish && sana < chiqish) cls += " oraliq";
      html += `<button type="button" class="${cls}" data-sana="${sana}" ${sana < bugun ? "disabled" : ""}
        aria-label="${k}-${OYLAR[m]}: ${izoh}${sana === kirish ? ", kirish" : sana === chiqish ? ", chiqish" : ""}">${k}</button>`;
    }
    $("kalendarTor").innerHTML = html;
    const joriy = new Date(new Date().getFullYear(), new Date().getMonth(), 1);
    $("oyOldingi").disabled = oy <= joriy;
    $("oyKeyingi").disabled = isoSana(new Date(yil, m + 1, 1)) > oxirgiKun;
  }

  $("oyOldingi").addEventListener("click", () => { oy = new Date(oy.getFullYear(), oy.getMonth() - 1, 1); chiz(); });
  $("oyKeyingi").addEventListener("click", () => { oy = new Date(oy.getFullYear(), oy.getMonth() + 1, 1); chiz(); });
  $("kalendarTor").addEventListener("click", (e) => {
    const b = e.target.closest("[data-sana]");
    if (!b || b.disabled) return;
    const sana = b.dataset.sana;
    if (tanlash === "chiqish" && sana > f.check_in.value) {
      f.check_out.value = sana;
      tanlash = "kirish";
    } else {
      if (bosh[sana] === 0) return xabarcha("Bu kun band. Yashil yoki sariq kunni tanlang", true);
      f.check_in.value = sana;
      f.check_out.value = isoSana(kunQosh(new Date(sana + "T00:00"), 1));
      tanlash = "chiqish";
    }
    f.check_in.dispatchEvent(new Event("change", { bubbles: true }));     // narx, bo'shlik va kalendar yangilanadi
    f.check_out.dispatchEvent(new Event("change", { bubbles: true }));
  });
  // Sana maydonlari o'zgarsa (qo'lda yozilsa ham) kalendar shu oyga o'tadi
  forma.addEventListener("change", (e) => {
    if (e.target === f.check_in && f.check_in.value) {
      const yangi = new Date(f.check_in.value + "T00:00");
      oy = new Date(yangi.getFullYear(), yangi.getMonth(), 1);
    }
    chiz();
  });

  oy = new Date(oy.getFullYear(), oy.getMonth(), 1);
  try {
    const data = await api(`/api/rooms/${x.id}/calendar?days=120`);
    data.nights.forEach((n) => { bosh[n.date] = n.free; });
    oxirgiKun = data.nights.length ? data.nights[data.nights.length - 1].date : bugun;
  } catch {
    $("kalendarTor").innerHTML = '<p class="izoh">Kalendarni yuklab bo\'lmadi. Sanalarni pastdagi maydonlarga yozing.</p>';
    return;
  }
  chiz();
}

/* ============ 4) Bron formasi: tekshiruv, narx va bo'shlik ============ */
// Qoidalar backend/schemas.py dagi DOC_RULES va telefon qoidasi bilan BIR XIL bo'lishi kerak
const HUJJAT_QOIDASI = {
  passport: { re: /^[A-Z]{2}\d{7}$/, namuna: "AB1234567", xabar: "Pasport raqami 2 ta harf va 7 ta raqamdan iborat bo'lishi kerak. Masalan: AB1234567" },
  id_card: { re: /^([A-Z]{2}\d{7}|\d{9})$/, namuna: "AA1234567", xabar: "ID-karta raqami 2 ta harf + 7 ta raqam (AA1234567) yoki 9 ta raqam bo'lishi kerak" },
  foreign_passport: { re: /^(?=.*\d)[A-Z0-9]{6,9}$/, namuna: "AB1234567", xabar: "Xalqaro pasport raqami 6–9 ta harf yoki raqam, kamida bitta raqam bo'lishi kerak" },
};
// Nikoh guvohnomasi: server bilan bir xil qoida (backend/schemas.py: CERT_RE)
const GUVOHNOMA_RE = /^(?=(?:\D*\d){5})[A-Za-z0-9\u0400-\u04FF \-]{5,30}$/;
const GUVOHNOMA_XABAR = "Nikoh guvohnomasi seriyasi va raqamini to'g'ri yozing (kamida 5 ta raqam). Masalan: I-TN 1234567";
const TELEFON_XABAR = "Telefon raqami noto'g'ri. Faqat raqam, bo'sh joy, tire, qavs va boshida + bo'lishi mumkin (9–15 ta raqam). Masalan: +998 90 123 45 67";

function bronFormasiniUla(forma, x) {
  const f = forma.elements;
  const hujjatXatosi = () => {
    const q = HUJJAT_QOIDASI[f.doc_type.value];
    const raqam = f.doc_number.value.replace(/[\s-]/g, "").toUpperCase();
    return q && !q.re.test(raqam) ? q.xabar : "";
  };
  const telefonXatosi = () => {
    const v = f.guest_phone.value.trim(), soni = v.replace(/\D/g, "").length;
    if (v === "") return "Telefon raqamini yozing — resepshn siz bilan shu raqam orqali bog'lanadi";
    return /^\+?[\d\s-]*(\(\d{1,5}\))?[\d\s-]*$/.test(v) && soni >= 9 && soni <= 15 && new Set(v.replace(/\D/g, "")).size > 1 ? "" : TELEFON_XABAR;
  };
  const hisobla = () => {
    const n = kechalar(f.check_in.value, f.check_out.value);
    // Qo'shimcha karavot: narxga kiritilganidan ortiq har mehmon uchun (server ham xuddi shunday hisoblaydi: services.calc_total)
    const ortiqcha = x.extra_bed_price ? Math.max(0, Number(f.guests.value) - x.included_guests) : 0;
    const kechalik = x.price_per_night + ortiqcha * x.extra_bed_price;
    $("kechaMatn").textContent = n > 30 ? "Eng ko'pi bilan 30 kecha"
      : n > 0 ? `${n} kecha × $${kechalik}` + (ortiqcha ? ` (xona $${x.price_per_night} + qo'shimcha karavot $${x.extra_bed_price})` : "")
      : "Sanalarni to'g'ri tanlang";
    $("jamiMatn").textContent = n > 0 && n <= 30 ? `Jami $${n * kechalik}` : "";
    bandlikniTekshir();
  };
  // Tanlangan sanalarda shu turdan nechta xona bo'shligini serverdan so'raymiz (GET /api/rooms?check_in&check_out)
  let tekshiruv = 0, bandTaymer;
  const tugma = forma.querySelector("button[type=submit]");
  function bandlikniTekshir() {
    clearTimeout(bandTaymer);
    const xabar = $("bandlikXabar");
    const n = kechalar(f.check_in.value, f.check_out.value);
    if (!(n > 0 && n <= 30)) { xabar.hidden = true; return; }
    bandTaymer = setTimeout(async () => {
      const meniki = ++tekshiruv;
      try {
        const royxat = await xonalarRoyxati({ check_in: f.check_in.value, check_out: f.check_out.value });
        if (meniki !== tekshiruv) return;
        const bu = royxat.find((r) => r.id === x.id);
        const qoldi = bu ? bu.remaining : null;
        if (qoldi === null || qoldi === undefined) { xabar.hidden = true; return; }
        xabar.className = "xabar toliq " + (qoldi > 0 ? "yaxshi" : "xato");
        xabar.textContent = qoldi > 0
          ? `Bu sanalarda shu turdan ${qoldi} ta xona bo'sh.`
          : "Bu sanalarda shu turdagi barcha xonalar band. Kalendardan yashil kunlarni tanlang yoki boshqa xona turini ko'ring.";
        xabar.hidden = false;
        if (!tugma.hidden) tugma.disabled = qoldi === 0;
      } catch { /* tekshirib bo'lmasa — server bron paytida baribir tekshiradi */ }
    }, 250);
  }
  // Oldin shu qurilmada bron qilgan bo'lsa — ism, email, telefon o'zi to'ladi (o'zgartirish mumkin)
  const eslangan = mehmonMalumoti();
  if (eslangan) {
    f.guest_name.value = eslangan.ism || "";
    f.guest_email.value = eslangan.email || "";
    f.guest_phone.value = eslangan.telefon || "";
  }
  sanalarniBogla(f.check_in, f.check_out);
  f.check_in.addEventListener("change", hisobla);
  f.check_out.addEventListener("change", hisobla);
  f.guests.addEventListener("input", hisobla);
  f.doc_type.addEventListener("change", () => { f.doc_number.placeholder = HUJJAT_QOIDASI[f.doc_type.value].namuna; });
  f.doc_number.addEventListener("input", () => {                // hujjat raqamidagi harflar doim katta bo'ladi
    const joy = f.doc_number.selectionStart;
    f.doc_number.value = f.doc_number.value.toUpperCase();
    f.doc_number.setSelectionRange(joy, joy);
  });
  f.is_couple.addEventListener("change", () => {
    $("guvohnomaQuti").hidden = !f.is_couple.checked;
    f.marriage_cert_number.required = f.is_couple.checked;
    if (f.is_couple.checked && Number(f.guests.value) < 2) f.guests.value = Math.min(2, x.capacity);
  });
  hisobla();

  forma.addEventListener("submit", async (e) => {
    e.preventDefault();
    const xabar = $("bronXabar");
    const tugma = forma.querySelector("button[type=submit]");
    // 1) Oddiy tekshiruv: bo'sh maydonlar, email, sanalar
    const muammo =
      (f.guest_name.value.trim().length < 2 && "Ism familiyani yozing") ||
      (!f.guest_email.checkValidity() && "Email manzilini to'g'ri yozing, masalan ali@mail.com") ||
      (kechalar(f.check_in.value, f.check_out.value) < 1 && "Chiqish sanasi kirish sanasidan keyin bo'lishi kerak") ||
      (kechalar(f.check_in.value, f.check_out.value) > 30 && "Eng ko'pi bilan 30 kecha bron qilish mumkin") ||
      (!(Number(f.guests.value) >= 1 && Number(f.guests.value) <= x.capacity) && `Bu xonaga 1 dan ${x.capacity} kishigacha joylashadi`) ||
      telefonXatosi() || hujjatXatosi() ||
      (f.is_couple.checked && !GUVOHNOMA_RE.test(f.marriage_cert_number.value.trim()) && GUVOHNOMA_XABAR);
    if (muammo) {
      xabar.className = "xabar xato toliq"; xabar.textContent = muammo; xabar.hidden = false;
      return;
    }
    tugma.disabled = true; tugma.textContent = "Yuborilmoqda..."; xabar.hidden = true;
    try {
      const b = await api("/api/bookings", { method: "POST", body: JSON.stringify({
        room_id: x.id,
        guest_name: f.guest_name.value.trim(),
        guest_email: f.guest_email.value.trim(),
        guest_phone: f.guest_phone.value.trim(),
        check_in: f.check_in.value,
        check_out: f.check_out.value,
        guests: Number(f.guests.value),
        doc_type: f.doc_type.value,
        doc_number: f.doc_number.value.trim(),
        is_couple: f.is_couple.checked,
        marriage_cert_number: f.is_couple.checked ? f.marriage_cert_number.value.trim() : null,
      }) });
      // Bron kodi va email "Bronlarim" sahifasida o'zi to'ldirilishi uchun brauzerda saqlanadi
      try { sessionStorage.setItem("oxirgiBron", JSON.stringify({ email: b.guest_email, kod: b.code })); } catch { /* e'tiborsiz */ }
      // Mehmon rozi bo'lsa ("eslab qol" belgisi): bron kodi yo'qolmasin deb bron va aloqa ma'lumoti shu qurilmada saqlanadi
      const eslab = f.eslab_qol.checked;
      if (eslab) bronniEslab(b);
      mehmonniEslab(eslab ? { ism: b.guest_name, email: b.guest_email, telefon: b.guest_phone } : null);
      xabar.className = "xabar yaxshi toliq";
      xabar.innerHTML = `<b>Bron tasdiqlandi!</b> Bron kodingiz: <b>${esc(b.code)}</b><br>
        ${esc(b.room_name)}, ${chiroyliSana(b.check_in)} — ${chiroyliSana(b.check_out)}, jami <b>$${b.total_price}</b>.<br>
        ${eslab ? `Bron shu qurilmada saqlandi — <a href="bronlarim.html">Bronlarim</a> sahifasida kodni yozmasdan ochiladi.`
          : `Bron kodini yozib oling — <a href="bronlarim.html">Bronlarim</a> sahifasida email va kod bilan ochiladi.`}
        <div class="bron-qr" id="yangiBronQr" hidden></div>`;
      xabar.hidden = false;
      qrniQoy($("yangiBronQr"), b, b.guest_email);
      forma.querySelectorAll("input, select").forEach((el) => (el.disabled = true));
      tugma.hidden = true;
    } catch (err) {
      xabar.className = "xabar xato toliq"; xabar.textContent = err.message; xabar.hidden = false;
      tugma.disabled = false; tugma.textContent = "Bron qilish";
    }
  });
}

/* ============ O'xshash xonalar ============ */
// Narxi va sig'imi yaqin, mehmon turi (kimlar uchun) mos keladigan 3 ta boshqa xona
async function oxshashXonalar(x) {
  try {
    const hammasi = await xonalarRoyxati();
    const umumiy = (a) => (a.suited_for || []).filter((k) => (x.suited_for || []).includes(k)).length;
    const farq = (a) => Math.abs(a.price_per_night - x.price_per_night) / x.price_per_night + Math.abs(a.capacity - x.capacity) * 0.35 - umumiy(a) * 0.15;
    const tanlov = hammasi.filter((a) => a.id !== x.id).sort((a, b) => farq(a) - farq(b)).slice(0, 3);
    if (!tanlov.length || !$("oxshash")) return;
    $("oxshash").innerHTML = tanlov.map((a) => `
      <button type="button" class="oxshash-karta" data-oxshash="${a.id}">
        ${a.image_url ? `<img src="${esc(kichikSurat(a.image_url, 240))}" alt="" width="240" height="160" loading="lazy">` : ""}
        <span><b>${esc(a.name)}</b><span class="izoh">$${a.price_per_night} / kecha · ${a.capacity} kishigacha · ${a.size_m2} m²</span></span>
      </button>`).join("");
    $("oxshashBolim").hidden = false;
    $("oxshash").onclick = (e) => {
      const t = e.target.closest("[data-oxshash]");
      const tanlangan = t && hammasi.find((a) => a.id === Number(t.dataset.oxshash));
      if (tanlangan) xonaOynasi(tanlangan);
    };
  } catch { /* o'xshash xonalar ixtiyoriy: xato bo'lsa bo'lim ko'rinmaydi */ }
}

/* ============ 5) Sharhlar ============ */
async function sharhlarniYukla(xonaId) {
  const quti = $("sharhlar");
  try {
    const royxat = await api(`/api/rooms/${xonaId}/reviews`);
    quti.innerHTML = royxat.length
      ? royxat.map((s) => `
        <div class="sharh">
          <div class="sharh-bosh"><b>${esc(s.author)}</b>
            <span><span class="xona-baho">${ikon("yulduz")} ${s.rating}</span> <span class="kayfiyat ${esc(s.sentiment)}" title="AI tahlili">${KAYFIYAT[s.sentiment] || ""}</span></span></div>
          <p>${esc(s.comment)}</p>
        </div>`).join("")
      : '<p class="izoh">Hali sharh yo\'q. Birinchi bo\'lib yozing.</p>';
  } catch {
    quti.innerHTML = '<p class="izoh">Sharhlarni yuklab bo\'lmadi.</p>';
  }
}

async function sharhYubor(e, xonaId) {
  e.preventDefault();
  const f = e.target, xabar = $("sharhXabar");
  try {
    const s = await api("/api/reviews", { method: "POST", body: JSON.stringify({
      room_id: xonaId, email: f.elements.email.value.trim(), code: f.elements.code.value.trim().toUpperCase(),
      author: f.elements.author.value.trim(), rating: Number(f.elements.rating.value), comment: f.elements.comment.value.trim() }) });
    xabar.className = "xabar yaxshi toliq";
    xabar.textContent = `Rahmat! AI sharhingiz kayfiyatini "${KAYFIYAT[s.sentiment]}" deb baholadi.`;
    f.elements.comment.value = "";
    sharhlarniYukla(xonaId);
  } catch (err) {
    xabar.className = "xabar xato toliq";
    xabar.textContent = err.message;
  }
  xabar.hidden = false;
}
