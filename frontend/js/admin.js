/* admin.js — Admin panel (admin.html, faqat xodimlar uchun): resepshn (QR-kod bilan mehmonni qabul qilish),
   mehmonlar bazasi (aloqa tugmalari, xodim izohi, CSV), statistika va barcha bronlar. Har so'rovda "X-Admin-Key" sarlavhasi yuboriladi. Kalit — serverdagi ADMIN_KEY (Render -> Environment).
   QR-kod havolasi: admin.html#bron=SR-2026-00001 — kirgandan keyin shu bron o'zi ochiladi. */

// Kalit odatda faqat shu oynada (sessionStorage) turadi. "Shu qurilmada eslab qolish" belgilansa —
// localStorage'ga ham yoziladi: telefonda har QR-kodni skanerlaganda kalitni qayta yozish shart bo'lmaydi.
let adminKaliti = "";
try { adminKaliti = sessionStorage.getItem("adminKalit") || localStorage.getItem("adminKalit") || ""; } catch { /* e'tiborsiz */ }
const kalitniUnut = () => { try { sessionStorage.removeItem("adminKalit"); localStorage.removeItem("adminKalit"); } catch { /* e'tiborsiz */ } };

async function adminSorov(yol, kalit = adminKaliti, method = "GET", tana = null) {
  const headers = { "X-Admin-Key": kalit };
  if (tana) headers["Content-Type"] = "application/json";
  const javob = await fetch(API + yol, { method, headers, body: tana ? JSON.stringify(tana) : undefined }).catch(() => null);
  if (!javob) throw new Error("Serverga ulanib bo'lmadi");
  const data = await javob.json().catch(() => ({}));
  if (javob.status === 401) throw new Error("Admin kaliti noto'g'ri");
  if (javob.status === 503) throw new Error(data.detail || "Admin paneli o'chiq: serverda ADMIN_KEY sozlanmagan");
  if (!javob.ok) throw new Error(typeof data.detail === "string" ? data.detail : javob.status === 422 ? "Ma'lumot noto'g'ri (izoh 1000 belgidan oshmasin)" : "Server xatosi");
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

/* ============ Mehmon bilan bog'lanish ============ */
// Telefonni xalqaro ko'rinishga keltiradi: "90 123 45 67" -> "+998901234567" (O'zbekiston raqami bo'lsa)
function xalqaroRaqam(tel) {
  const r = String(tel || "").replace(/\D/g, "");
  if (r.length === 9) return "+998" + r;
  if (r.length >= 10 && r.length <= 15) return "+" + r;
  return "";
}

// Telefonda (sensorli ekran) qo'ng'iroq va SMS to'g'ridan-to'g'ri ochiladi. Kompyuterda odatda telefon yo'q —
// shuning uchun u yerda tugma raqamni nusxalaydi va xodimga telefonidan terishni aytadi.
const telefondami = () => window.matchMedia("(pointer: coarse)").matches;

function aloqaTugmalari(m) {
  const raqam = xalqaroRaqam(m.phone);
  const mavzu = `Silk Road Grand Hotel${m.code ? " — bron " + m.code : ""}`;
  const salom = `Assalomu alaykum, ${m.name}! Silk Road Grand Hotel'dan bezovta qilyapmiz${m.code ? ` (bron ${m.code})` : ""}.`;
  const t = (href, nom, { tashqi = false, turi = "", izoh = "" } = {}) =>
    `<a class="btn btn-oddiy btn-kichik" href="${esc(href)}"${tashqi ? ' target="_blank" rel="noopener"' : ""}${turi ? ` data-aloqa="${turi}" data-raqam="${esc(raqam)}"` : ""}${izoh ? ` title="${esc(izoh)}"` : ""}>${nom}</a>`;
  return `<div class="aloqa-tugmalar">${[
    raqam && t("tel:" + raqam, "📞 Qo'ng'iroq", { turi: "tel", izoh: "Telefonda — darhol qo'ng'iroq; kompyuterda — raqam nusxalanadi" }),
    raqam && t("sms:" + raqam, "💬 SMS", { turi: "sms", izoh: "Telefonda — SMS oynasi ochiladi; kompyuterda — raqam nusxalanadi" }),
    raqam && t(`https://wa.me/${raqam.slice(1)}?text=${encodeURIComponent(salom)}`, "WhatsApp", { tashqi: true, izoh: "WhatsApp (ilova yoki WhatsApp Web) — salom matni tayyor turadi" }),
    raqam && t("https://t.me/" + raqam, "Telegram", { tashqi: true, izoh: "Mijoz Telegram sozlamasida raqami bo'yicha topishga ruxsat bergan bo'lsa ochiladi" }),
    m.email && t(`mailto:${m.email}?subject=${encodeURIComponent(mavzu)}&body=${encodeURIComponent(salom + "\n\n")}`, "✉️ Email", { izoh: "Kompyuterdagi pochta dasturida ochiladi" }),
    m.email && t(`https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(m.email)}&su=${encodeURIComponent(mavzu)}&body=${encodeURIComponent(salom + "\n\n")}`, "Gmail", { tashqi: true, izoh: "Brauzerda Gmail orqali xat yozish" }),
    raqam && `<button class="btn btn-oddiy btn-kichik" type="button" data-nusxa="${esc(raqam)}">📋 Raqamni nusxalash</button>`,
  ].filter(Boolean).join("")}</div>`;
}

async function nusxala(matn) {
  try { await navigator.clipboard.writeText(matn); return true; } catch { return false; }
}

// Qo'ng'iroq/SMS kompyuterda: raqamni nusxalab, xodimga aytamiz (telefonda havola o'zi ishlaydi)
document.addEventListener("click", async (e) => {
  const tel = e.target.closest("a[data-aloqa]");
  const nusxa = e.target.closest("[data-nusxa]");
  if (tel && !telefondami()) {
    e.preventDefault();
    const ok = await nusxala(tel.dataset.raqam);
    xabarcha(ok ? `Raqam nusxalandi: ${tel.dataset.raqam}. Kompyuterda ${tel.dataset.aloqa === "tel" ? "qo'ng'iroq" : "SMS"} yo'q — telefoningizdan tering yoki WhatsApp/Telegram tugmasini bosing.`
                : `Raqam: ${tel.dataset.raqam} — telefoningizdan tering.`);
  }
  if (nusxa) {
    const ok = await nusxala(nusxa.dataset.nusxa);
    xabarcha(ok ? `Raqam nusxalandi: ${nusxa.dataset.nusxa}` : `Raqam: ${nusxa.dataset.nusxa}`);
  }
});

/* ============ Mehmonlar bazasi ============ */
let mehmonlar = [];

function mehmonKarta(g) {
  const b = g.last_booking;
  return `
    <article class="mehmon-karta" data-email="${esc(g.email)}">
      <div class="resepshn-bosh"><b>${esc(g.name)}</b>${g.in_house ? '<span class="holat joylashgan">Hozir mehmonxonada</span>' : ""}</div>
      <p class="izoh">${esc(g.email)}${g.phone ? " · " + esc(g.phone) : " · telefon yo'q"}</p>
      <p>Bronlar: <b>${g.bookings}</b>${g.cancelled ? ` · bekor qilingan: ${g.cancelled}` : ""} · jami: <b>$${g.total_spent}</b></p>
      <p class="izoh">Oxirgi bron: ${esc(b.code)} · ${esc(b.room_name)} · ${chiroyliSana(b.check_in)} — ${chiroyliSana(b.check_out)}</p>
      ${aloqaTugmalari({ name: g.name, email: g.email, phone: g.phone, code: b.code })}
      <label class="mehmon-izoh">Xodim izohi
        <textarea rows="2" maxlength="1000" placeholder="Masalan: kechqurun qo'ng'iroq qilishni so'radi">${esc(g.note)}</textarea></label>
      <div class="mehmon-izoh-pastki"><button class="btn btn-kichik" type="button" data-izoh-saqla>Izohni saqlash</button>
        <span class="izoh" data-izoh-holat>${g.note_updated_at ? "Saqlangan: " + vaqt(g.note_updated_at) : ""}</span></div>
    </article>`;
}

async function mehmonlarniYukla(q = $("mehmonQidiruv").value) {
  const d = await adminSorov(`/api/admin/guests?q=${encodeURIComponent((q || "").trim())}`);
  mehmonlar = d.guests;
  $("mehmonSoni").textContent = `(${d.total})`;
  $("mehmonRoyxat").innerHTML = d.guests.map(mehmonKarta).join("") || '<p class="izoh">Mehmon topilmadi.</p>';
}

let qidiruvTaymer;
$("mehmonQidiruv").addEventListener("input", () => {
  clearTimeout(qidiruvTaymer);
  qidiruvTaymer = setTimeout(() => mehmonlarniYukla().catch((err) => {
    $("mehmonRoyxat").innerHTML = `<p class="xabar xato">${esc(err.message)}</p>`;
  }), 300);
});

$("mehmonRoyxat").addEventListener("click", async (e) => {
  const t = e.target.closest("[data-izoh-saqla]");
  if (!t) return;
  const karta = t.closest(".mehmon-karta");
  const holat = karta.querySelector("[data-izoh-holat]");
  t.disabled = true;
  try {
    const n = await adminSorov("/api/admin/guests/note", adminKaliti, "PUT", { email: karta.dataset.email, note: karta.querySelector("textarea").value });
    const g = mehmonlar.find((x) => x.email === n.email);
    if (g) { g.note = n.note; g.note_updated_at = n.updated_at; }
    holat.textContent = "Saqlandi: " + vaqt(n.updated_at);
    xabarcha("Izoh saqlandi");
  } catch (err) {
    holat.textContent = err.message;
  } finally {
    t.disabled = false;
  }
});

// CSV (Excel ochadi): ";" ajratgich, UTF-8 BOM; "=+-@" bilan boshlangan qiymat formula bo'lib ketmasligi uchun "'" qo'yiladi
function csvQiymat(v) {
  let s = String(v ?? "");
  if (/^[=+\-@]/.test(s)) s = "'" + s;
  return /[";\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

$("mehmonCsv").addEventListener("click", () => {
  const sarlavha = ["Ism", "Email", "Telefon", "Bronlar", "Bekor qilingan", "Jami ($)", "Oxirgi bron", "Kirish", "Chiqish", "Bron kodlari", "Izoh"];
  const qatorlar = mehmonlar.map((g) => [g.name, g.email, g.phone, g.bookings, g.cancelled, g.total_spent, g.last_booking.code,
    g.last_booking.check_in, g.last_booking.check_out, g.codes.join(", "), g.note]);
  const csv = "\ufeff" + [sarlavha, ...qatorlar].map((q) => q.map(csvQiymat).join(";")).join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
  a.download = `mehmonlar-${new Date().toISOString().slice(0, 10)}.csv`;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});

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
      ${ixcham ? "" : aloqaTugmalari({ name: b.guest_name, email: b.guest_email, phone: b.guest_phone, code: b.code })}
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
    await Promise.all([bugungiRoyxat(), yukla(adminKaliti), mehmonlarniYukla().catch(() => {})]);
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
  try {
    sessionStorage.setItem("adminKalit", kalit);
    if ($("kalitEslab").checked) localStorage.setItem("adminKalit", kalit);
  } catch { /* e'tiborsiz */ }
  $("panel").hidden = false; $("kirishForma").hidden = true; $("kirishXato").hidden = true; $("qrEslatma").hidden = true;
  await Promise.all([bugungiRoyxat().catch(() => {}), mehmonlarniYukla("").catch((err) => {
    $("mehmonRoyxat").innerHTML = `<p class="xabar xato">${esc(err.message)}</p>`;
  })]);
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
$("chiqish").addEventListener("click", () => {
  kalitniUnut(); adminKaliti = "";
  location.href = location.pathname; // sahifani toza holatda qayta ochadi
});
$("kalitKorsat").addEventListener("change", (e) => { $("adminKalit").type = e.target.checked ? "text" : "password"; });
$("kalitEslab").addEventListener("change", (e) => { if (!e.target.checked) { try { localStorage.removeItem("adminKalit"); } catch { /* e'tiborsiz */ } } });
try { $("kalitEslab").checked = !!localStorage.getItem("adminKalit"); } catch { /* e'tiborsiz */ }

if (adminKaliti) panelniOch(adminKaliti).catch(() => { adminKaliti = ""; kalitniUnut(); });
