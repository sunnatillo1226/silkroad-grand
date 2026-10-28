/* umumiy.js — BARCHA sahifalarda ishlaydigan umumiy qism.
   Tuzilishi:
     1) Yordamchilar: $, esc, ikon, sana funksiyalari
     2) Backend bilan aloqa: api(), mehmonxona(), xonalarRoyxati()
     3) Xabarcha (toast) va "server uyg'onmoqda" belgisi
     4) Menyu (telefonda ochiladi/yopiladi), tepaga tugmasi
     5) Pastki qism: telefon, manzil, AI holati (GET /api/hotel, /api/health)
     6) AI chat (har sahifada pastki o'ng burchakda; suhbat sahifalar orasida saqlanadi)
   Har bir sahifaning o'z fayli bor (js/bosh.js, js/xonalar.js, ...) — ular shu fayldagi funksiyalardan foydalanadi. */

const API = window.APP_CONFIG.API_URL;

/* ============ 1) Yordamchilar ============ */
const $ = (id) => document.getElementById(id);

// Foydalanuvchi yoki serverdan kelgan matnni HTML ichiga xavfsiz qo'yish (XSS'dan himoya)
const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// Kichik chiziqli belgilar (SVG). Ishlatish: ikon("users")
const IKONLAR = {
  users: '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v2M16 3.1a4 4 0 0 1 0 7.8M22 21v-2a4 4 0 0 0-3-3.9"/>',
  maydon: '<path d="M8 3H5a2 2 0 0 0-2 2v3M21 8V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3M16 21h3a2 2 0 0 0 2-2v-3"/>',
  karavot: '<path d="M2 4v16M2 8h18a2 2 0 0 1 2 2v10M2 17h20M6 8v9"/>',
  qavat: '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M12 6h.01M16 6h.01M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01"/>',
  yulduz: '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
  korinish: '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
  sparkle: '<path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8 1.8.7-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/>',
  chat: '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 8.6 8.6 0 0 1-3.8-.9L3 20l1.1-4.2A8.4 8.4 0 0 1 3 11.5 8.5 8.5 0 0 1 12 3a8.5 8.5 0 0 1 9 8.5z"/>',
  tepaga: '<path d="M12 19V5M5 12l7-7 7 7"/>',
  xona: '<path d="M3 21V8l9-5 9 5v13M9 21v-7h6v7"/>',
};
const ikon = (nom) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true" focusable="false">${IKONLAR[nom] || ""}</svg>`;

// Sanalar: "2026-10-29" ko'rinishida (mahalliy vaqt bo'yicha, UTC siljishisiz)
const isoSana = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const kunQosh = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const kechalar = (a, b) => Math.round((new Date(b) - new Date(a)) / 86400000);
const OYLAR = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentabr", "oktabr", "noyabr", "dekabr"];
const chiroyliSana = (iso) => { const [y, m, d] = String(iso).split("-").map(Number); return y ? `${d}-${OYLAR[m - 1]} ${y}` : ""; };

// Ikki sana maydonini bog'laydi: chiqish sanasi doim kirishdan keyin bo'ladi
function sanalarniBogla(kirish, chiqish, kirishQiymat, chiqishQiymat) {
  const bugun = new Date();
  kirish.min = isoSana(bugun);
  chiqish.min = isoSana(kunQosh(bugun, 1));
  if (kirishQiymat !== undefined) kirish.value = kirishQiymat;
  if (chiqishQiymat !== undefined) chiqish.value = chiqishQiymat;
  kirish.addEventListener("change", () => {
    if (!kirish.value) return;
    const min = isoSana(kunQosh(new Date(kirish.value + "T00:00"), 1));
    chiqish.min = min;
    if (!chiqish.value || chiqish.value < min) chiqish.value = min;
  });
}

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
    el.textContent = "Server uyg'onmoqda, bir necha soniya kuting...";
    document.body.appendChild(el);
  }
  if (el) el.hidden = !korsat;
}

/* ============ 4) Menyu va tepaga tugmasi ============ */
(() => {
  const tugma = $("menyuTugma");
  const menyu = $("menyu");
  if (!tugma || !menyu) return;
  const yop = () => { document.body.classList.remove("menyu-ochiq"); tugma.setAttribute("aria-expanded", "false"); tugma.setAttribute("aria-label", "Menyuni ochish"); };
  tugma.addEventListener("click", () => {
    const ochiq = document.body.classList.toggle("menyu-ochiq");
    tugma.setAttribute("aria-expanded", String(ochiq));
    tugma.setAttribute("aria-label", ochiq ? "Menyuni yopish" : "Menyuni ochish");
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && document.body.classList.contains("menyu-ochiq")) { yop(); tugma.focus(); } });
  menyu.addEventListener("click", (e) => { if (e.target.closest("a")) yop(); });
  window.matchMedia("(min-width: 1181px)").addEventListener("change", yop);
})();

(() => {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "tepaga";
  btn.setAttribute("aria-label", "Sahifa boshiga qaytish");
  btn.innerHTML = ikon("tepaga");
  document.body.appendChild(btn);
  const tekshir = () => {
    btn.classList.toggle("korinadi", window.scrollY > 900);
    document.body.classList.toggle("pastga", window.scrollY > 320);   // bosh sahifada chat tugmasi qidiruvni yopmasligi uchun
  };
  window.addEventListener("scroll", tekshir, { passive: true });
  tekshir();
  btn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
})();

/* ============ 5) Pastki qism va umumiy ma'lumotlar ============ */
// data-h="phone" kabi belgilangan joylarga /api/hotel dagi qiymat yoziladi (telefon, manzil, check-in vaqti...)
function umumiyMalumot(h) {
  document.querySelectorAll("[data-h]").forEach((el) => {
    const qiymat = h[el.dataset.h];
    if (qiymat === undefined || qiymat === null) return;
    el.textContent = qiymat;
    if (el.dataset.h === "phone") el.href = "tel:" + String(qiymat).replace(/[^\d+]/g, "");
    if (el.dataset.h === "email") el.href = "mailto:" + qiymat;
  });
}
mehmonxona().then(umumiyMalumot).catch(() => { /* asosiy matnlar HTML ichida bor */ });
api("/api/health").then((h) => {
  const el = $("aiHolat");
  if (el) el.textContent = h.ai_enabled
    ? "AI faol: chat va sharh tahlili Hugging Face modeli bilan ishlaydi."
    : "AI zaxira rejimida: chat mehmonxonaning tayyor ma'lumotlari asosida javob beradi.";
}).catch(() => {});

/* ============ 6) AI chat ============ */
const chat = (() => {
  const TAKLIFLAR = ["Eng arzon xona qaysi?", "Nonushta bormi?", "Check-in vaqti?", "Avtoturargoh bormi?", "Qanday hujjat kerak?", "Valet xizmati qanday?"];
  let xabarlar = [];
  try { xabarlar = JSON.parse(sessionStorage.getItem("chat") || "[]"); } catch { xabarlar = []; }
  const saqla = () => { try { sessionStorage.setItem("chat", JSON.stringify(xabarlar.slice(-20))); } catch { /* e'tiborsiz */ } };

  const tugma = document.createElement("button");
  tugma.type = "button";
  tugma.className = "chat-tugma";
  tugma.id = "chatTugma";
  tugma.innerHTML = `${ikon("chat")}<span>AI yordamchi</span>`;
  const panel = document.createElement("aside");
  panel.className = "chat-panel";
  panel.id = "chatPanel";
  panel.hidden = true;
  panel.setAttribute("aria-label", "AI yordamchi");
  panel.innerHTML = `
    <div class="chat-bosh"><strong>AI yordamchi</strong><button type="button" id="chatYopish" aria-label="Chatni yopish">&times;</button></div>
    <div class="chat-log" id="chatLog" role="log" aria-live="polite"></div>
    <div class="chat-takliflar" id="chatTakliflar"></div>
    <form class="chat-forma" id="chatForma">
      <input id="chatMatn" type="text" maxlength="500" placeholder="Savolingizni yozing..." autocomplete="off" aria-label="Savolingiz">
      <button class="btn" type="submit" aria-label="Yuborish">Yuborish</button>
    </form>`;
  document.body.append(tugma, panel);

  const log = $("chatLog");
  function pufak(rol, matn, manba, suratlar) {
    const el = document.createElement("div");
    el.className = "pufak " + (rol === "user" ? "men" : "bot");
    el.textContent = matn;
    if (suratlar && suratlar.length) {
      const tor = document.createElement("div");
      tor.className = "chat-suratlar";
      suratlar.forEach((s) => {
        const a = document.createElement("a");
        a.href = s.src; a.target = "_blank"; a.rel = "noopener";
        const img = document.createElement("img");
        img.src = s.src; img.alt = s.caption || "Surat"; img.loading = "lazy";
        a.appendChild(img);
        tor.appendChild(a);
      });
      el.appendChild(tor);
    }
    if (manba) {
      const s = document.createElement("small");
      s.textContent = manba === "ai" ? "AI javobi" : "Tayyor javob";
      el.appendChild(s);
    }
    log.appendChild(el);
    log.scrollTop = log.scrollHeight;
    return el;
  }
  function takliflar(royxat) {
    const quti = $("chatTakliflar");
    quti.replaceChildren(...royxat.map((t) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; return b; }));
  }

  let band = false;
  async function yubor(matn) {
    if (band) return;
    band = true;
    pufak("user", matn);
    xabarlar.push({ role: "user", content: matn });
    const kutish = pufak("assistant", "Yozmoqda...");
    try {
      const data = await api("/api/ai/chat", { method: "POST", body: JSON.stringify({ messages: xabarlar.slice(-20) }) });
      kutish.remove();
      pufak("assistant", data.answer, data.source, data.images);
      xabarlar.push({ role: "assistant", content: data.answer });
      saqla();
      if (data.suggestions && data.suggestions.length) takliflar(data.suggestions);
    } catch (err) {
      xabarlar.pop();
      kutish.textContent = err.message + " Resepshn: +998 71 000 00 00";
    } finally {
      band = false;
    }
  }

  function och() {
    panel.hidden = false;
    tugma.hidden = true;
    if (!log.children.length) {
      pufak("assistant", "Assalomu alaykum! Men mehmonxonaning AI yordamchisiman. Xona, narx, nonushta yoki xizmatlar haqida so'rang.");
      xabarlar.forEach((x) => pufak(x.role, x.content));
      takliflar(TAKLIFLAR);
    }
    $("chatMatn").focus();
  }
  function yop() { panel.hidden = true; tugma.hidden = false; tugma.focus(); }

  tugma.addEventListener("click", och);
  $("chatYopish").addEventListener("click", yop);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !panel.hidden) yop(); });
  $("chatForma").addEventListener("submit", (e) => {
    e.preventDefault();
    const matn = $("chatMatn").value.trim();
    if (!matn) return;
    $("chatMatn").value = "";
    yubor(matn);
  });
  $("chatTakliflar").addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") yubor(e.target.textContent); });
  return { och, yubor };
})();
