/* suratlar.js — Suratlar sahifasi (suratlar.html): bo'limlar (tablar), suratlar to'ri va katta ko'rish oynasi.
   Ma'lumot: GET /api/hotel -> gallery ([{group, src, caption}]). Klaviatura: ← → suratlar, Esc yopadi. */

let galereya = [], joriyBolim = "", joriyRoyxat = [], joriyIndeks = 0;

function bolimniKorsat(bolim) {
  joriyBolim = bolim;
  const bolimlar = [...new Set(galereya.map((g) => g.group))];
  $("tablar").innerHTML = bolimlar.map((b) =>
    `<button type="button" role="tab" aria-selected="${b === bolim}" tabindex="${b === bolim ? 0 : -1}" data-bolim="${esc(b)}">${esc(b)}</button>`).join("");
  joriyRoyxat = galereya.filter((g) => g.group === bolim);
  $("galereya").innerHTML = joriyRoyxat.map((g, i) => `
    <button type="button" data-i="${i}" aria-label="${esc(g.caption)}: katta ko'rish">
      <img src="${esc(kichikSurat(g.src))}" alt="${esc(g.caption)}" width="600" height="400" loading="lazy"><span>${esc(g.caption)}</span>
    </button>`).join("");
}

$("tablar").addEventListener("click", (e) => {
  const b = e.target.closest("[data-bolim]");
  if (b) bolimniKorsat(b.dataset.bolim);
});
// Tablar orasida ← → tugmalari bilan yurish (klaviatura bilan ishlovchilar uchun)
$("tablar").addEventListener("keydown", (e) => {
  if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
  const tablar = [...$("tablar").querySelectorAll("[role=tab]")];
  const i = tablar.findIndex((t) => t.dataset.bolim === joriyBolim);
  const keyingi = tablar[(i + (e.key === "ArrowRight" ? 1 : -1) + tablar.length) % tablar.length];
  bolimniKorsat(keyingi.dataset.bolim);
  $("tablar").querySelector(`[data-bolim="${CSS.escape(keyingi.dataset.bolim)}"]`).focus();
});

// Katta ko'rish oynasi
const korgich = $("korgich");
function korsat(i) {
  joriyIndeks = (i + joriyRoyxat.length) % joriyRoyxat.length;
  const g = joriyRoyxat[joriyIndeks];
  $("korgichSurat").src = g.src;
  $("korgichSurat").alt = g.caption;
  $("korgichIzoh").textContent = `${g.caption} (${joriyIndeks + 1} / ${joriyRoyxat.length})`;
}
$("galereya").addEventListener("click", (e) => {
  const b = e.target.closest("[data-i]");
  if (!b) return;
  korsat(Number(b.dataset.i));
  korgich.showModal();
});
$("korgichOldingi").addEventListener("click", () => korsat(joriyIndeks - 1));
$("korgichKeyingi").addEventListener("click", () => korsat(joriyIndeks + 1));
$("korgichYopish").addEventListener("click", () => korgich.close());
korgich.addEventListener("click", (e) => { if (e.target === korgich || e.target.tagName === "FIGURE") korgich.close(); });
korgich.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") korsat(joriyIndeks - 1);
  if (e.key === "ArrowRight") korsat(joriyIndeks + 1);
});

mehmonxona().then((h) => {
  galereya = h.gallery;
  bolimniKorsat(galereya[0]?.group || "");
}).catch((err) => {
  $("galereya").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
});
