/* umumiy/sahifa.js — 3-modul: har bir sahifadagi umumiy qismlar.
   Ichida: menyu (telefonda ochiladi/yopiladi), "tepaga" tugmasi, pastki qismdagi telefon/manzil (data-h), AI holati.
   Kerak: yordamchi.js ($, ikon), aloqa.js (api, mehmonxona). */

/* ============ 4) Menyu va tepaga tugmasi ============ */
(() => {
  const tugma = $("menyuTugma");
  const menyu = $("menyu");
  if (!tugma || !menyu) return;
  // Juda tor telefonda (≤ 340px) tepadagi «Bron qilish» tugmasi sig'maydi — shuning uchun u menyu ichida ham bor
  if (!menyu.querySelector(".menyu-cta")) menyu.insertAdjacentHTML("beforeend", '<a href="xonalar.html" class="menyu-cta">Bron qilish</a>');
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

/* ============ AI qidiruv maydoni: uzun matn ko'rinib tursin ============ */
// <textarea data-bir-qator>: matn uzaygan sari maydon pastga kengayadi; Enter — formani yuboradi (yangi qator ochmaydi)
document.querySelectorAll("textarea[data-bir-qator]").forEach((t) => {
  const moslash = () => { t.style.height = "auto"; t.style.height = t.scrollHeight + 2 + "px"; };
  t.addEventListener("input", () => {
    if (/\n/.test(t.value)) t.value = t.value.replace(/\s*\n\s*/g, " ");
    moslash();
  });
  t.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); t.form.requestSubmit(); }
  });
  if (t.value) moslash();
  window.addEventListener("resize", moslash);
});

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
    ? `AI faol: chat, AI qidiruv va sharh tahlili sun'iy intellekt modeli bilan ishlaydi (${h.model}).`
    : "AI zaxira rejimida: chat mehmonxonaning tayyor ma'lumotlari asosida javob beradi.";
}).catch(() => {});
