/* bronlarim.js — Mening bronlarim sahifasi (bronlarim.html): bronni email + bron kodi bilan topish,
   o'zgartirish (xona turi, sanalar, mehmonlar, telefon) va bekor qilish.
   API: GET /api/bookings?email=&code= · PATCH /api/bookings/{id}?email=&code= · POST /api/bookings/{id}/cancel?email=&code= */

let xonaTurlari = [];
const sorovQismi = (email, kod) => `email=${encodeURIComponent(email)}&code=${encodeURIComponent(kod)}`;

// Hozirgina bron qilingan bo'lsa, email va kod o'zi to'ldiriladi (xona oynasi brauzerda saqlab qo'yadi)
try {
  const oxirgi = JSON.parse(sessionStorage.getItem("oxirgiBron") || "null");
  if (oxirgi) { $("bEmail").value = oxirgi.email; $("bKod").value = oxirgi.kod; }
} catch { /* e'tiborsiz */ }

function bronKarta(b, email) {
  const bugun = isoSana(new Date());
  const joylashgan = Boolean(b.checked_in_at);
  const ozgartirsaBoladi = b.status === "confirmed" && b.check_in >= bugun && !joylashgan;   // boshlangan bronni o'zgartirib bo'lmaydi
  const holat = bronHolati(b);
  return `
    <article class="bron ${b.status}">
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
      ${b.status === "confirmed" && !b.checked_out_at ? `<div class="bron-qr" data-qr="${b.id}" data-kod="${esc(b.code)}" hidden></div>` : ""}
      ${joylashgan ? `<p class="izoh">Siz ${chiroyliSana(b.checked_in_at.slice(0, 10))} kuni joylashgansiz. Bronni o'zgartirish faqat resepshn orqali.</p>` : ""}
      ${b.status === "confirmed" && !joylashgan ? `
      <div class="bron-tugmalar">
        ${ozgartirsaBoladi ? `<button class="btn btn-kichik" type="button" data-ochish="${b.id}" aria-expanded="false" aria-controls="ozgartirish-${b.id}">O'zgartirish</button>` : ""}
        <button class="btn btn-xavf btn-kichik" type="button" data-bekor="${b.id}">Bekor qilish</button>
      </div>` : ""}
      ${ozgartirsaBoladi ? `
      <form class="ozgartirish" id="ozgartirish-${b.id}" data-id="${b.id}" data-email="${esc(email)}" data-kod="${esc(b.code)}" hidden>
        <label class="toliq">Xona turi
          <select name="room_id">${xonaTurlari.map((x) => `<option value="${x.id}" ${x.id === b.room_id ? "selected" : ""}>${esc(x.name)} — $${x.price_per_night}/kecha, ${x.capacity} kishigacha</option>`).join("")}</select>
        </label>
        <label>Kirish <input name="check_in" type="date" required min="${bugun}" value="${b.check_in}"></label>
        <label>Chiqish <input name="check_out" type="date" required min="${bugun}" value="${b.check_out}"></label>
        <label>Mehmonlar <input name="guests" type="number" min="1" max="10" required value="${b.guests}"></label>
        <label>Telefon <input name="guest_phone" type="tel" maxlength="30" placeholder="+998 90 123 45 67" value="${esc(b.guest_phone || "")}"></label>
        <p class="izoh toliq">Narx yangi xona va kechalar soniga qarab qayta hisoblanadi. Tanlangan xona shu sanalarda band bo'lsa, bron o'zgarmaydi.</p>
        <p class="xabar xato toliq" hidden></p>
        <div class="bron-tugmalar toliq"><button class="btn" type="submit">Saqlash</button><button class="btn btn-oddiy" type="button" data-yopish="${b.id}">Yopish</button></div>
      </form>` : ""}
    </article>`;
}

async function bronniKorsat(email, kod) {
  const natija = $("bronNatija");
  natija.innerHTML = '<p class="izoh">Qidirilmoqda...</p>';
  try {
    if (!xonaTurlari.length) xonaTurlari = await xonalarRoyxati().catch(() => []);
    // Bronni ko'rish uchun email VA bron kodi birga kerak — begona odam faqat email bilan ko'ra olmaydi
    const royxat = await api(`/api/bookings?${sorovQismi(email, kod)}`);
    natija.innerHTML = royxat.length
      ? royxat.map((b) => bronKarta(b, email)).join("")
      : '<p class="bosh-holat">Bron topilmadi. Email va bron kodini tekshiring (masalan SR-2026-00001).</p>';
    natija.querySelectorAll("[data-qr]").forEach((q) => qrniQoy(q, q.dataset.qr, email, q.dataset.kod));
  } catch (err) {
    natija.innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
  }
}

$("bronForma").addEventListener("submit", (e) => {
  e.preventDefault();
  bronniKorsat($("bEmail").value.trim(), $("bKod").value.trim().toUpperCase());
});

$("bronNatija").addEventListener("click", async (e) => {
  const och = e.target.closest("[data-ochish]"), yop = e.target.closest("[data-yopish]"), bekor = e.target.closest("[data-bekor]");
  if (och || yop) {
    const id = (och || yop).dataset.ochish || (och || yop).dataset.yopish;
    const forma = $("ozgartirish-" + id);
    forma.hidden = !och;
    document.querySelector(`[data-ochish="${id}"]`)?.setAttribute("aria-expanded", String(!!och));
    if (och) forma.querySelector("select").focus();
  }
  if (bekor && confirm("Bronni bekor qilishni xohlaysizmi? Buni ortga qaytarib bo'lmaydi.")) {
    const email = $("bEmail").value.trim(), kod = $("bKod").value.trim().toUpperCase();
    try {
      await api(`/api/bookings/${bekor.dataset.bekor}/cancel?${sorovQismi(email, kod)}`, { method: "POST" });
      xabarcha("Bron bekor qilindi");
      bronniKorsat(email, kod);
    } catch (err) { xabarcha(err.message, true); }
  }
});

$("bronNatija").addEventListener("submit", async (e) => {
  const forma = e.target.closest(".ozgartirish");
  if (!forma) return;
  e.preventDefault();
  const xato = forma.querySelector(".xabar");
  const f = forma.elements;
  xato.hidden = true;
  if (f.check_out.value <= f.check_in.value) { xato.textContent = "Chiqish sanasi kirish sanasidan keyin bo'lishi kerak"; xato.hidden = false; return; }
  try {
    await api(`/api/bookings/${forma.dataset.id}?${sorovQismi(forma.dataset.email, forma.dataset.kod)}`, {
      method: "PATCH",
      body: JSON.stringify({ room_id: Number(f.room_id.value), check_in: f.check_in.value, check_out: f.check_out.value, guests: Number(f.guests.value), guest_phone: f.guest_phone.value.trim() }),
    });
    xabarcha("Bron o'zgartirildi");
    bronniKorsat(forma.dataset.email, forma.dataset.kod);
  } catch (err) {
    xato.textContent = err.message; xato.hidden = false;
  }
});
