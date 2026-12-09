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

/* ============ Shu qurilmada saqlash (brauzer xotirasi, faqat shu telefon/kompyuterda) ============ */
// Bron kodi va QR-kod yo'qolmasligi uchun: qilingan bronlar va mehmonning aloqa ma'lumotlari shu brauzerda eslab qolinadi.
// Hujjat raqami HECH QACHON saqlanmaydi.
const QURILMA_BRONLARI = "saqlanganBronlar", MEHMON_MALUMOTI = "mehmonMalumoti";

function xotiradanOl(kalit, standart) {
  try { return JSON.parse(localStorage.getItem(kalit) || "null") ?? standart; } catch { return standart; }
}
function xotiragaYoz(kalit, qiymat) {
  try { qiymat === null ? localStorage.removeItem(kalit) : localStorage.setItem(kalit, JSON.stringify(qiymat)); } catch { /* xotira yopiq */ }
}

const qurilmaBronlari = () => (Array.isArray(xotiradanOl(QURILMA_BRONLARI, [])) ? xotiradanOl(QURILMA_BRONLARI, []) : []);

function bronniEslab(b) {
  const yozuv = { kod: b.code, email: b.guest_email, xona: b.room_name, kirish: b.check_in, chiqish: b.check_out, holat: b.status };
  xotiragaYoz(QURILMA_BRONLARI, [yozuv, ...qurilmaBronlari().filter((x) => x.kod !== b.code)].slice(0, 20));
}
function bronniUnut(kod) {
  xotiragaYoz(QURILMA_BRONLARI, qurilmaBronlari().filter((x) => x.kod !== kod));
}
const mehmonMalumoti = () => xotiradanOl(MEHMON_MALUMOTI, null);
const mehmonniEslab = (m) => xotiragaYoz(MEHMON_MALUMOTI, m ? { ism: m.ism, email: m.email, telefon: m.telefon } : null);

/* ============ QR-kod: ko'rsatish, yuklab olish, kalendarga qo'shish, ulashish ============ */
function faylniYukla(nom, blob) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = nom;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1500);
}

// QR-kod rasmini (PNG) yasaydi: oq fon, ostida bron kodi va sanalar — galereyada saqlansa ham tushunarli bo'ladi
function qrPng(svg, b) {
  return new Promise((ok, yoq) => {
    const rasm = new Image();
    rasm.onload = () => {
      const c = document.createElement("canvas");
      c.width = 720; c.height = 860;
      const x = c.getContext("2d");
      x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height);
      x.drawImage(rasm, 60, 50, 600, 600);
      x.fillStyle = "#1b2a4a"; x.textAlign = "center";
      x.font = "bold 44px sans-serif"; x.fillText(b.code, 360, 720);
      x.font = "28px sans-serif"; x.fillText(`Silk Road Grand Hotel · ${b.check_in} — ${b.check_out}`, 360, 770);
      x.fillText("Resepshnda shu kodni ko'rsating", 360, 815);
      try { c.toBlob((blob) => (blob ? ok(blob) : yoq(new Error("png"))), "image/png"); } catch (e) { yoq(e); }
    };
    rasm.onerror = () => yoq(new Error("svg"));
    rasm.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(svg);
  });
}

// Kalendar fayli (.ics): telefon/Google/Outlook kalendariga qo'shiladi, 1 kun oldin eslatadi, ichida bron kodi bor
function qrIcs(b) {
  const sana = (s) => s.replace(/-/g, "");
  const qochir = (t) => String(t).replace(/[\\;,]/g, (m) => "\\" + m).replace(/\n/g, "\\n");
  const havola = new URL("bronlarim.html", location.href).href;
  const qatorlar = [
    "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Silk Road Grand Hotel//Bron//UZ", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
    "BEGIN:VEVENT", `UID:${b.code}@silkroad-grand`, `DTSTAMP:${new Date().toISOString().replace(/[-:]/g, "").slice(0, 15)}Z`,
    `DTSTART;VALUE=DATE:${sana(b.check_in)}`, `DTEND;VALUE=DATE:${sana(b.check_out)}`,
    `SUMMARY:${qochir(`Silk Road Grand Hotel — bron ${b.code}`)}`,
    `LOCATION:${qochir("Silk Road Grand Hotel, Toshkent")}`,
    `DESCRIPTION:${qochir(`Bron kodi: ${b.code}\nXona: ${b.room_name}\nCheck-in 14:00 dan, check-out 12:00 gacha.\nResepshnda QR-kodni yoki bron kodini ko'rsating.\nBronni ko'rish: ${havola}`)}`,
    "BEGIN:VALARM", "TRIGGER:-P1D", "ACTION:DISPLAY", `DESCRIPTION:${qochir(`Ertaga Silk Road Grand Hotel — bron ${b.code}`)}`, "END:VALARM",
    "END:VEVENT", "END:VCALENDAR",
  ];
  return new Blob([qatorlar.join("\r\n")], { type: "text/calendar;charset=utf-8" });
}

// QR-kod (SVG) serverda yasaladi va shu yerda qutiga qo'yiladi; resepshn uni telefon kamerasi bilan skanerlaydi.
// b — bron ({id, code, room_name, check_in, check_out}); email — bron emaili.
async function qrniQoy(quti, b, email) {
  if (!quti) return;
  try {
    const q = await api(`/api/bookings/${b.id}/qr?email=${encodeURIComponent(email)}&code=${encodeURIComponent(b.code)}`);
    quti.innerHTML = `<figure class="qr-rasm" role="img" aria-label="Bron ${esc(q.code)} QR-kodi">${q.svg}</figure>
      <figcaption><b>Resepshn uchun QR-kod</b><span>Kelganingizda telefoningizdan shu kodni ko'rsating — xodim skanerlab, sizni bir zumda joylashtiradi. Kod: ${esc(q.code)}</span>
        <span class="qr-saqlash-izoh">QR-kod yo'qolmasligi uchun saqlab qo'ying:</span>
        <span class="qr-tugmalar">
          <button class="btn btn-oddiy btn-kichik" type="button" data-qr-png>Rasm qilib saqlash</button>
          <button class="btn btn-oddiy btn-kichik" type="button" data-qr-ics>Kalendarga qo'shish</button>
          <button class="btn btn-oddiy btn-kichik" type="button" data-qr-ulash>${navigator.share ? "Ulashish" : "Kodni nusxalash"}</button>
        </span></figcaption>`;
    quti.hidden = false;
    quti.querySelector("[data-qr-png]").addEventListener("click", async () => {
      try { faylniYukla(`bron-${b.code}.png`, await qrPng(q.svg, b)); }
      catch { faylniYukla(`bron-${b.code}.svg`, new Blob([q.svg], { type: "image/svg+xml" })); }
      xabarcha("QR-kod rasmi yuklab olindi");
    });
    quti.querySelector("[data-qr-ics]").addEventListener("click", () => {
      faylniYukla(`bron-${b.code}.ics`, qrIcs(b));
      xabarcha("Kalendar fayli yuklab olindi — oching va kalendaringizga qo'shing");
    });
    quti.querySelector("[data-qr-ulash]").addEventListener("click", async () => {
      const matn = `Silk Road Grand Hotel — bron ${b.code}\n${b.room_name}, ${chiroyliSana(b.check_in)} — ${chiroyliSana(b.check_out)}\nBronni ko'rish: ${new URL("bronlarim.html", location.href).href}`;
      try {
        if (navigator.share) await navigator.share({ title: `Bron ${b.code}`, text: matn });
        else { await navigator.clipboard.writeText(matn); xabarcha("Bron kodi va havola nusxalandi"); }
      } catch { /* foydalanuvchi bekor qildi */ }
    });
  } catch { quti.hidden = true; }
}

