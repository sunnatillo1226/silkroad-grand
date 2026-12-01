/* umumiy/yordamchi.js — 1-modul: kichik yordamchi funksiyalar (boshqa hamma fayllar ishlatadi).
   Ichida: $ (elementni topish), esc (matnni xavfsiz qilish), ikon (SVG belgilar), sana funksiyalari, sanalarniBogla.
   Hech qanday boshqa faylga bog'liq emas — shuning uchun BIRINCHI ulanadi. */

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

// Kichik surat (kartochkalar uchun): "img/x.jpg" -> "img/x.jpg?w=640".
// Internetda (Netlify) netlify.toml dagi qoida uni 640px kenglikka kichraytirib, WebP qilib beradi (~3-4 marta yengil).
// Kompyuterda ?w= e'tiborsiz qoladi va asl surat ochiladi — hech narsa buzilmaydi.
const kichikSurat = (src, kenglik = 640) => (/^\/?img\/.+\.jpe?g$/i.test(src || "") ? `${src}?w=${kenglik}` : src);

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
