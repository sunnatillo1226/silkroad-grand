/* admin.js — Admin panel (admin.html, faqat xodimlar uchun): resepshn (QR-kod bilan mehmonni qabul qilish),
   statistika va barcha bronlar. Har so'rovda "X-Admin-Key" sarlavhasi yuboriladi. Kalit — serverdagi ADMIN_KEY (Render -> Environment).
   QR-kod havolasi: admin.html#bron=SR-2026-00001 — kirgandan keyin shu bron o'zi ochiladi. */

let adminKaliti = "";
try { adminKaliti = sessionStorage.getItem("adminKalit") || ""; } catch { /* e'tiborsiz */ }

async function adminSorov(yol, kalit = adminKaliti, method = "GET") {
  const javob = await fetch(API + yol, { method, headers: { "X-Admin-Key": kalit } }).catch(() => null);
  if (!javob) throw new Error("Serverga ulanib bo'lmadi");
  const data = await javob.json().catch(() => ({}));
  if (javob.status === 401) throw new Error("Admin kaliti noto'g'ri");
  if (javob.status === 503) throw new Error(data.detail || "Admin paneli o'chiq: serverda ADMIN_KEY sozlanmagan");
  if (!javob.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Server xatosi");
  return data;
}

function ustunlar(quti, qatorlar) {
  const eng = Math.max(0, ...qatorlar.map((q) => q.qiymat));
  quti.innerHTML = qatorlar.length
    ? qatorlar.map((q) => `
      <div class="ustun-qator"><span>${esc(q.nom)}</span>
        <div><div class="ustun" style="width:${eng ? Math.max(4, (q.qiymat / eng) * 100) : 0}%;${q.rang ? "background:" + q.rang : ""}"></div></div>
        <b>${q.qiymat}</b></div>`).join("")
    : '<p class="izoh">Hozircha ma\'lumot yo\'q.</p>';
}

async function yukla(kalit) {
  const [s, bronlar] = await Promise.all([adminSorov("/api/admin/stats", kalit), adminSorov("/api/admin/bookings", kalit)]);
  const karta = (qiymat, nom) => `<div class="stat"><b>${qiymat}</b><span>${nom}</span></div>`;
  $("statistika").innerHTML =
    karta(s.confirmed_bookings, "Tasdiqlangan bronlar") + karta("$" + s.revenue, "Umumiy tushum") +
    karta(s.occupancy_percent + "%", `Bugun band (${s.occupied_now} / ${s.total_rooms} xona)`) +
    karta(s.cancelled_bookings, "Bekor qilinganlar");
  ustunlar($("xonaBoyicha"), s.bookings_by_room.map((r) => ({ nom: r.room, qiymat: r.count })));
  ustunlar($("kayfiyat"), [
    { nom: "Ijobiy", qiymat: s.sentiments.positive, rang: "#2e7d57" },
    { nom: "Neytral", qiymat: s.sentiments.neutral, rang: "#8a94a8" },
    { nom: "Salbiy", qiymat: s.sentiments.negative, rang: "#b03a48" },
  ]);
  $("bronQatorlar").innerHTML = bronlar.map((b) => {
    const h = bronHolati(b);
    return `
    <tr><td>${b.id}</td><td>${esc(b.guest_name)}<br><span class="izoh">${esc(b.guest_email)}</span></td>
    <td>${esc(b.room_name)}</td><td>${b.check_in} — ${b.check_out}</td><td>$${b.total_price}</td>
    <td><span class="holat ${h.sinf}">${h.matn}</span></td></tr>`;
  }).join("") || '<tr><td colspan="6" class="izoh">Bronlar yo\'q</td></tr>';
}

/* ============ Resepshn ============ */
// Server vaqtni UTC'da saqlaydi — xodimga Toshkent vaqtida ko'rsatamiz
const vaqt = (iso) => (iso ? new Date(/[zZ]|[+-]\d\d:?\d\d$/.test(iso) ? iso : iso + "Z")
  .toLocaleString("ru-RU", { timeZone: "Asia/Tashkent", day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }) : "");

function resepshnKarta(b, ixcham = false) {
  const h = bronHolati(b);
  const tugma = b.status !== "confirmed" ? ""
    : !b.checked_in_at ? `<button class="btn btn-firuza btn-kichik" type="button" data-keldi="${b.id}">Mehmon keldi</button>`
    : !b.checked_out_at ? `<button class="btn btn-oddiy btn-kichik" type="button" data-ketdi="${b.id}">Mehmon ketdi</button>` : "";
  return `
    <article class="resepshn-karta${ixcham ? " ixcham" : ""}">
      <div class="resepshn-bosh"><div><b>${esc(b.guest_name)}</b> <span class="izoh">${esc(b.code)}</span></div>
        <span class="holat ${h.sinf}">${h.matn}</span></div>
      <p>${esc(b.room_name)} · ${chiroyliSana(b.check_in)} — ${chiroyliSana(b.check_out)} · ${b.guests} kishi</p>
      ${ixcham ? "" : `<p class="izoh">${esc(b.guest_email)}${b.guest_phone ? " · " + esc(b.guest_phone) : ""}${b.doc_number_masked ? " · hujjat " + esc(b.doc_number_masked) : ""}${b.is_couple ? " · er-xotin (guvohnoma ko'riladi)" : ""}</p>`}
      ${b.checked_in_at ? `<p class="izoh">Keldi: ${vaqt(b.checked_in_at)}${b.checked_out_at ? " · Ketdi: " + vaqt(b.checked_out_at) : ""} (Toshkent vaqti)</p>` : ""}
      <p class="xabar xato" hidden></p>
      ${tugma}
    </article>`;
}

async function bugungiRoyxat() {
  const t = await adminSorov("/api/admin/today");
  $("kelishSoni").textContent = `(${t.arrivals.length})`;
  $("ichkaridaSoni").textContent = `(${t.in_house.length}${t.departures_today ? `, bugun ketadi: ${t.departures_today}` : ""})`;
  $("keladiganlar").innerHTML = t.arrivals.map((b) => resepshnKarta(b, true)).join("") || '<p class="izoh">Bugun kutilayotgan mehmon yo\'q.</p>';
  $("ichkarida").innerHTML = t.in_house.map((b) => resepshnKarta(b, true)).join("") || '<p class="izoh">Hozir joylashgan mehmon yo\'q.</p>';
}

async function kodBilanTop(kod) {
  const quti = $("topilganBron");
  kod = (kod || "").trim().toUpperCase();
  if (!kod) return;
  $("kodMatn").value = kod;
  quti.innerHTML = '<p class="izoh">Qidirilmoqda...</p>';
  try {
    quti.innerHTML = resepshnKarta(await adminSorov(`/api/admin/bookings/find?code=${encodeURIComponent(kod)}`));
  } catch (err) {
    quti.innerHTML = `<p class="xabar xato">${esc(err.message)}</p>`;
  }
  $("resepshn").scrollIntoView({ behavior: "smooth", block: "start" });
}

$("kodForma").addEventListener("submit", (e) => { e.preventDefault(); kodBilanTop($("kodMatn").value); });

$("resepshn").addEventListener("click", async (e) => {
  const t = e.target.closest("[data-keldi], [data-ketdi]");
  if (!t) return;
  const amal = t.dataset.keldi ? "check-in" : "check-out";
  const id = t.dataset.keldi || t.dataset.ketdi;
  t.disabled = true;
  try {
    const b = await adminSorov(`/api/admin/bookings/${id}/${amal}`, adminKaliti, "POST");
    xabarcha(amal === "check-in" ? `${b.guest_name} joylashtirildi` : `${b.guest_name} chiqib ketdi deb belgilandi`);
    if ($("topilganBron").innerHTML.trim()) $("topilganBron").innerHTML = resepshnKarta(b);
    await Promise.all([bugungiRoyxat(), yukla(adminKaliti)]);
  } catch (err) {
    const x = t.closest(".resepshn-karta")?.querySelector(".xabar");
    if (x) { x.textContent = err.message; x.hidden = false; }
    t.disabled = false;
  }
});

// QR-kod havolasi: admin.html#bron=SR-2026-00001
const hashKod = () => (decodeURIComponent(location.hash).match(/bron=(SR-\d{4}-\d{1,9})/i) || [])[1] || "";

async function panelniOch(kalit) {
  await yukla(kalit);
  adminKaliti = kalit;
  try { sessionStorage.setItem("adminKalit", kalit); } catch { /* e'tiborsiz */ }
  $("panel").hidden = false; $("kirishForma").hidden = true; $("kirishXato").hidden = true; $("qrEslatma").hidden = true;
  await bugungiRoyxat().catch(() => {});
  if (hashKod()) kodBilanTop(hashKod());
}

$("kirishForma").addEventListener("submit", async (e) => {
  e.preventDefault();
  const tugma = e.target.querySelector("button");
  tugma.disabled = true;
  try {
    await panelniOch($("adminKalit").value);
  } catch (err) {
    $("kirishXato").textContent = err.message; $("kirishXato").hidden = false;
  } finally {
    tugma.disabled = false;
  }
});

window.addEventListener("hashchange", () => { if (adminKaliti && hashKod()) kodBilanTop(hashKod()); });

if (hashKod()) {
  $("qrEslatma").textContent = `QR-kod: ${hashKod().toUpperCase()}. Bronni ochish uchun admin kalitini kiriting.`;
  $("qrEslatma").hidden = false;
}
if (adminKaliti) panelniOch(adminKaliti).catch(() => { adminKaliti = ""; try { sessionStorage.removeItem("adminKalit"); } catch { /* e'tiborsiz */ } });
