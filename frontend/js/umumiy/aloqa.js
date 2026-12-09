/* umumiy/aloqa.js — 2-modul: backend (server) bilan aloqa.
   Ichida: api() — barcha so'rovlar shu orqali ketadi; mehmonxona(), xonalarRoyxati();
           xabarcha() — ekranda qisqa xabar; serverBelgisi() — "server uyg'onmoqda" belgisi.
   Kerak: yordamchi.js ($), config.js (backend manzili). */

const API = window.APP_CONFIG.API_URL;

/* ============ 2) Backend bilan aloqa ============ */

// Backendga so'rov. Xato bo'lsa — foydalanuvchiga tushunarli matn bilan Error tashlaydi.
// Bepul server (Render) 15 daqiqa ishlatilmasa uxlaydi: 3 soniyadan uzoq kutilsa, "server uyg'onmoqda" belgisi chiqadi.
let kutilayotgan = 0;
async function api(yol, sozlama = {}) {
  kutilayotgan++;
  const taymer = setTimeout(() => serverBelgisi(true), 3000);
  let javob;
  try {
    javob = await fetch(API + yol, { ...sozlama, headers: { "Content-Type": "application/json", ...(sozlama.headers || {}) } });
  } catch {
    throw new Error("Serverga ulanib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.");
  } finally {
    clearTimeout(taymer);
    if (--kutilayotgan === 0) serverBelgisi(false);
  }
  const data = await javob.json().catch(() => ({}));
  if (!javob.ok) {
    // FastAPI: oddiy xato -> detail: "matn"; maydon xatosi -> detail: [ {loc, msg} ]
    const birinchi = Array.isArray(data.detail) ? data.detail[0] : null;
    const ozXabar = birinchi && /^Value error, /.test(birinchi.msg || "") ? birinchi.msg.replace("Value error, ", "") : "";
    const maydon = birinchi && birinchi.loc ? birinchi.loc[birinchi.loc.length - 1] : "";
    const NOMLAR = { doc_number: "Hujjat raqami", doc_type: "Hujjat turi", guest_name: "Ism", guest_email: "Email", guest_phone: "Telefon", guests: "Mehmonlar soni", comment: "Sharh", author: "Ism" };
    const matn = Array.isArray(data.detail)
      ? ozXabar || (NOMLAR[maydon] ? `${NOMLAR[maydon]} noto'g'ri kiritilgan` : "Ma'lumotlar noto'g'ri kiritilgan")
      : data.detail;
    throw new Error(matn || "Xatolik yuz berdi. Birozdan keyin qayta urinib ko'ring.");
  }
  return data;
}

// Mehmonxona haqidagi ma'lumot (GET /api/hotel). Sahifalar orasida 10 daqiqa brauzerda saqlanadi — tezroq ochiladi.
async function mehmonxona() {
  try {
    const saqlangan = JSON.parse(sessionStorage.getItem("mehmonxona") || "null");
    if (saqlangan && Date.now() - saqlangan.vaqt < 10 * 60 * 1000) return saqlangan.data;
  } catch { /* brauzer saqlashga ruxsat bermasa — oddiy so'rov yuboramiz */ }
  const data = await api("/api/hotel");
  try { sessionStorage.setItem("mehmonxona", JSON.stringify({ vaqt: Date.now(), data })); } catch { /* e'tiborsiz */ }
  return data;
}

// Xonalar ro'yxati (GET /api/rooms). parametrlar: { check_in, check_out, guests, room_type, suited_for }
function xonalarRoyxati(parametrlar = {}) {
  const p = new URLSearchParams();
  Object.entries(parametrlar).forEach(([k, v]) => { if (v !== "" && v !== null && v !== undefined) p.set(k, v); });
  return api("/api/rooms" + (p.toString() ? "?" + p : ""));
}

/* ============ 3) Xabarcha va server belgisi ============ */
let xabarchaTaymer;
function xabarcha(matn, xato = false) {
  let el = $("xabarcha");
  if (!el) {
    el = document.createElement("div");
    el.id = "xabarcha";
    el.setAttribute("role", "status");
    el.setAttribute("aria-live", "polite");
    document.body.appendChild(el);
  }
  el.textContent = matn;
  el.className = "xabarcha" + (xato ? " xato" : "");
  el.hidden = false;
  clearTimeout(xabarchaTaymer);
  xabarchaTaymer = setTimeout(() => (el.hidden = true), 4500);
}

function serverBelgisi(korsat) {
  let el = $("serverBelgisi");
  if (!el && korsat) {
    el = document.createElement("div");
    el.id = "serverBelgisi";
    el.className = "server-uygonmoqda";
    el.setAttribute("role", "status");
    el.setAttribute("data-nosnippet", "");      // Google qidiruv tavsifiga tushmasin
    el.textContent = "Server uyg'onmoqda, bir necha soniya kuting...";
    document.body.appendChild(el);
  }
  if (el) el.hidden = !korsat;
}

/* ============ Bron holati va QR-kodi (Bronlarim, xona oynasi va admin panel uchun umumiy) ============ */
function bronHolati(b) {
  if (b.status === "cancelled") return { matn: "Bekor qilingan", sinf: "cancelled" };
  if (b.checked_out_at) return { matn: "Chiqib ketgan", sinf: "ketgan" };
  if (b.checked_in_at) return { matn: "Joylashgan", sinf: "joylashgan" };
  return { matn: "Tasdiqlangan", sinf: "confirmed" };
}

// QR-kod (SVG) serverda yasaladi va shu yerda qutiga qo'yiladi; resepshn uni telefon kamerasi bilan skanerlaydi
async function qrniQoy(quti, id, email, kod) {
  if (!quti) return;
  try {
    const q = await api(`/api/bookings/${id}/qr?email=${encodeURIComponent(email)}&code=${encodeURIComponent(kod)}`);
    quti.innerHTML = `<figure class="qr-rasm" role="img" aria-label="Bron ${esc(q.code)} QR-kodi">${q.svg}</figure>
      <figcaption><b>Resepshn uchun QR-kod</b><span>Kelganingizda telefoningizdan shu kodni ko'rsating — xodim skanerlab, sizni bir zumda joylashtiradi. Kod: ${esc(q.code)}</span></figcaption>`;
    quti.hidden = false;
  } catch { quti.hidden = true; }
}

