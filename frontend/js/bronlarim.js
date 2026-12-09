/* bronlarim.js — Mening bronlarim sahifasi (bronlarim.html): bronni email + bron kodi bilan topish,
   shu qurilmada saqlangan bronlar (kodsiz ochish), kod yo'qolsa email + hujjat raqami bilan tiklash,
   o'zgartirish (xona, sanalar, mehmonlar; ism, email, telefon), QR-kodni saqlash va bekor qilish.
   API: GET /api/bookings?email=&code= · POST /api/bookings/recover · PATCH /api/bookings/{id}?email=&code=
        POST /api/bookings/{id}/cancel?email=&code= */

let xonaTurlari = [];
const sorovQismi = (email, kod) => `email=${encodeURIComponent(email)}&code=${encodeURIComponent(kod)}`;

/* ============ Shu qurilmada saqlangan bronlar ============ */
function qurilmaRoyxatiniChiz() {
  const royxat = qurilmaBronlari();
  $("qurilmaBronlari").hidden = !royxat.length;
  $("qurilmaRoyxat").innerHTML = royxat.map((x) => `
    <li><div><b>${esc(x.kod)}</b> · ${esc(x.xona || "")}<br>
      <span class="izoh">${x.kirish ? `${chiroyliSana(x.kirish)} — ${chiroyliSana(x.chiqish)}` : ""}${x.holat === "cancelled" ? " · bekor qilingan" : ""}</span></div>
      <span class="qurilma-tugmalar">
        <button class="btn btn-kichik" type="button" data-qurilma-och="${esc(x.kod)}">Ochish</button>
        <button class="btn btn-oddiy btn-kichik" type="button" data-qurilma-unut="${esc(x.kod)}" aria-label="${esc(x.kod)} ni ro'yxatdan olib tashlash">Olib tashlash</button>
      </span></li>`).join("");
}

$("qurilmaRoyxat").addEventListener("click", (e) => {
  const och = e.target.closest("[data-qurilma-och]"), unut = e.target.closest("[data-qurilma-unut]");
  if (och) {
    const x = qurilmaBronlari().find((y) => y.kod === och.dataset.qurilmaOch);
    if (!x) return;
    $("bEmail").value = x.email; $("bKod").value = x.kod;
    bronniKorsat(x.email, x.kod);
  }
  if (unut) { bronniUnut(unut.dataset.qurilmaUnut); qurilmaRoyxatiniChiz(); }
});

/* ============ Bron kartasi ============ */
function bronKarta(b) {
  const bugun = isoSana(new Date());
  const joylashgan = Boolean(b.checked_in_at);
  const tahrirlasaBoladi = b.status === "confirmed" && !joylashgan;
  const sanaOzgaradi = tahrirlasaBoladi && b.check_in >= bugun;          // boshlangan bronda sana/xona o'zgarmaydi
  const holat = bronHolati(b);
  return `
    <article class="bron ${b.status}" data-id="${b.id}" data-email="${esc(b.guest_email)}" data-kod="${esc(b.code)}">
      <div class="bron-bosh">
        <div><h2>${esc(b.room_name)}</h2><span class="izoh">Bron kodi: <b>${esc(b.code)}</b></span></div>
        <span class="holat ${holat.sinf}">${holat.matn}</span>
      </div>
      <dl class="bron-malumot">
        <div><dt>Kirish</dt><dd>${chiroyliSana(b.check_in)}</dd></div>
        <div><dt>Chiqish</dt><dd>${chiroyliSana(b.check_out)}</dd></div>
        <div><dt>Mehmonlar</dt><dd>${b.guests} kishi</dd></div>
        <div><dt>Jami narx</dt><dd>$${b.total_price}</dd></div>
      </dl>
      <p class="izoh bron-aloqa">Mehmon: <b>${esc(b.guest_name)}</b> · ${esc(b.guest_email)}${b.guest_phone ? " · " + esc(b.guest_phone) : " · telefon yozilmagan"}</p>
      ${b.status === "confirmed" && !b.checked_out_at ? `<div class="bron-qr" data-qr hidden></div>` : ""}
      ${joylashgan ? `<p class="izoh">Siz ${chiroyliSana(b.checked_in_at.slice(0, 10))} kuni joylashgansiz. Bronni o'zgartirish faqat resepshn orqali.</p>` : ""}
      ${tahrirlasaBoladi ? `
      <div class="bron-tugmalar">
        <button class="btn btn-kichik" type="button" data-ochish="${b.id}" aria-expanded="false" aria-controls="ozgartirish-${b.id}">${sanaOzgaradi ? "O'zgartirish" : "Ma'lumotlarni tahrirlash"}</button>
        ${sanaOzgaradi ? `<button class="btn btn-xavf btn-kichik" type="button" data-bekor="${b.id}">Bekor qilish</button>` : ""}
      </div>
      <form class="ozgartirish" id="ozgartirish-${b.id}" data-sana="${sanaOzgaradi ? 1 : ""}" hidden>
        ${sanaOzgaradi ? `
        <label class="toliq">Xona turi
          <select name="room_id">${xonaTurlari.map((x) => `<option value="${x.id}" ${x.id === b.room_id ? "selected" : ""}>${esc(x.name)} — $${x.price_per_night}/kecha, ${x.capacity} kishigacha</option>`).join("")}</select>
        </label>
        <label>Kirish <input name="check_in" type="date" required min="${bugun}" value="${b.check_in}"></label>
        <label>Chiqish <input name="check_out" type="date" required min="${bugun}" value="${b.check_out}"></label>
        <label>Mehmonlar <input name="guests" type="number" min="1" max="10" required value="${b.guests}"></label>` : `
        <p class="izoh toliq">Kirish sanasi o'tgan: sana, xona va bekor qilishni resepshn hal qiladi. Ism, email va telefonni shu yerda tuzatishingiz mumkin.</p>`}
        <label>Ism familiya <input name="guest_name" required minlength="2" maxlength="100" autocomplete="name" value="${esc(b.guest_name)}"></label>
        <label>Email <input name="guest_email" type="email" required autocomplete="email" value="${esc(b.guest_email)}"></label>
        <label>Telefon <input name="guest_phone" type="tel" required maxlength="30" autocomplete="tel" placeholder="+998 90 123 45 67" value="${esc(b.guest_phone || "")}"></label>
        <p class="izoh toliq">${sanaOzgaradi ? "Narx yangi xona va kechalar soniga qarab qayta hisoblanadi. Tanlangan xona shu sanalarda band bo'lsa, bron o'zgarmaydi. " : ""}Emailni o'zgartirsangiz, keyin bronni yangi email bilan ochasiz.</p>
        <p class="xabar xato toliq" hidden></p>
        <div class="bron-tugmalar toliq"><button class="btn" type="submit">Saqlash</button><button class="btn btn-oddiy" type="button" data-yopish="${b.id}">Yopish</button></div>
      </form>` : ""}
    </article>`;
}

function royxatniChiz(royxat, bosh) {
  const natija = $("bronNatija");
  natija.innerHTML = royxat.length ? royxat.map(bronKarta).join("") : `<p class="bosh-holat">${bosh}</p>`;
  royxat.forEach((b) => {
    // Mehmon rozi bo'lsa — bron shu qurilmada saqlanadi (keyingi safar kodsiz ochiladi); oldin saqlangan bo'lsa holati yangilanadi
    if ($("qurilmadaSaqla").checked || qurilmaBronlari().some((y) => y.kod === b.code)) bronniEslab(b);
    const quti = natija.querySelector(`article[data-id="${b.id}"] [data-qr]`);
    if (quti) qrniQoy(quti, b, b.guest_email);
  });
  qurilmaRoyxatiniChiz();
}

async function bronniKorsat(email, kod) {
  $("bronNatija").innerHTML = '<p class="izoh">Qidirilmoqda...</p>';
  try {
    if (!xonaTurlari.length) xonaTurlari = await xonalarRoyxati().catch(() => []);
    // Bronni ko'rish uchun email VA bron kodi birga kerak — begona odam faqat email bilan ko'ra olmaydi
    const royxat = await api(`/api/bookings?${sorovQismi(email, kod)}`);
    royxatniChiz(royxat, "Bron topilmadi. Email va bron kodini tekshiring (masalan SR-2026-00001). Kod yo'qolgan bo'lsa — pastdagi «Bron kodini unutdingizmi?» bo'limidan foydalaning.");
  } catch (err) {
    $("bronNatija").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
  }
}

$("bronForma").addEventListener("submit", (e) => {
  e.preventDefault();
  bronniKorsat($("bEmail").value.trim(), $("bKod").value.trim().toUpperCase());
});

// Kod yo'qolgan bo'lsa: email + hujjat raqami bilan faol bronlar (kodi va QR-kodi bilan)
$("tiklashForma").addEventListener("submit", async (e) => {
  e.preventDefault();
  const tugma = e.target.querySelector("button");
  tugma.disabled = true;
  $("bronNatija").innerHTML = '<p class="izoh">Qidirilmoqda...</p>';
  try {
    if (!xonaTurlari.length) xonaTurlari = await xonalarRoyxati().catch(() => []);
    const royxat = await api("/api/bookings/recover", { method: "POST", body: JSON.stringify({ email: $("tEmail").value.trim(), doc_number: $("tHujjat").value.trim() }) });
    royxatniChiz(royxat, "Faol bron topilmadi. Email va hujjat raqamini bronda qanday yozgan bo'lsangiz, shunday kiriting. Yordam kerak bo'lsa — resepshnga qo'ng'iroq qiling.");
    if (royxat.length) { $("bEmail").value = royxat[0].guest_email; $("bKod").value = royxat[0].code; }
  } catch (err) {
    $("bronNatija").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
  } finally {
    tugma.disabled = false;
  }
});
$("tHujjat").addEventListener("input", (e) => { e.target.value = e.target.value.toUpperCase(); });

$("bronNatija").addEventListener("click", async (e) => {
  const och = e.target.closest("[data-ochish]"), yop = e.target.closest("[data-yopish]"), bekor = e.target.closest("[data-bekor]");
  if (och || yop) {
    const id = (och || yop).dataset.ochish || (och || yop).dataset.yopish;
    const forma = $("ozgartirish-" + id);
    forma.hidden = !och;
    document.querySelector(`[data-ochish="${id}"]`)?.setAttribute("aria-expanded", String(!!och));
    if (och) forma.querySelector("select, input").focus();
  }
  if (bekor && confirm("Bronni bekor qilishni xohlaysizmi? Buni ortga qaytarib bo'lmaydi.")) {
    const karta = bekor.closest("article");
    try {
      await api(`/api/bookings/${karta.dataset.id}/cancel?${sorovQismi(karta.dataset.email, karta.dataset.kod)}`, { method: "POST" });
      xabarcha("Bron bekor qilindi");
      bronniKorsat(karta.dataset.email, karta.dataset.kod);
    } catch (err) { xabarcha(err.message, true); }
  }
});

$("bronNatija").addEventListener("submit", async (e) => {
  const forma = e.target.closest(".ozgartirish");
  if (!forma) return;
  e.preventDefault();
  const karta = forma.closest("article");
  const xato = forma.querySelector(".xabar");
  const f = forma.elements;
  xato.hidden = true;
  const tana = { guest_name: f.guest_name.value.trim(), guest_email: f.guest_email.value.trim(), guest_phone: f.guest_phone.value.trim() };
  if (!tana.guest_phone) { xato.textContent = "Telefon raqamini yozing — resepshn siz bilan shu raqam orqali bog'lanadi"; xato.hidden = false; return; }
  if (forma.dataset.sana) {
    if (f.check_out.value <= f.check_in.value) { xato.textContent = "Chiqish sanasi kirish sanasidan keyin bo'lishi kerak"; xato.hidden = false; return; }
    Object.assign(tana, { room_id: Number(f.room_id.value), check_in: f.check_in.value, check_out: f.check_out.value, guests: Number(f.guests.value) });
  }
  try {
    const b = await api(`/api/bookings/${karta.dataset.id}?${sorovQismi(karta.dataset.email, karta.dataset.kod)}`, { method: "PATCH", body: JSON.stringify(tana) });
    xabarcha(b.guest_email !== karta.dataset.email ? "Saqlandi. Endi bronni yangi email bilan ochasiz" : "Bron o'zgartirildi");
    const eslangan = mehmonMalumoti();
    if (eslangan && eslangan.email === karta.dataset.email) mehmonniEslab({ ism: b.guest_name, email: b.guest_email, telefon: b.guest_phone });
    $("bEmail").value = b.guest_email; $("bKod").value = b.code;
    bronniKorsat(b.guest_email, b.code);
  } catch (err) {
    xato.textContent = err.message; xato.hidden = false;
  }
});

/* ============ Sahifa ochilganda ============ */
// Hozirgina bron qilingan bo'lsa — email va kod o'zi to'ladi; aks holda eslab qolingan email
try {
  const oxirgi = JSON.parse(sessionStorage.getItem("oxirgiBron") || "null");
  if (oxirgi) { $("bEmail").value = oxirgi.email; $("bKod").value = oxirgi.kod; }
} catch { /* e'tiborsiz */ }
if (!$("bEmail").value) {
  const m = mehmonMalumoti(), q = qurilmaBronlari()[0];
  $("bEmail").value = m?.email || q?.email || "";
}
$("tEmail").value = $("bEmail").value;
qurilmaRoyxatiniChiz();
