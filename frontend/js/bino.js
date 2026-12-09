/* bino.js — Bino sahifasi (bino.html): qavatlar kesimi (bosiladi), qavat ma'lumoti, kirish va balkondan ko'rinish.
   Ma'lumot: GET /api/hotel -> floors, entrance, balcony_view. Qavat xonalari Xonalar sahifasiga havola (xonalar.html?xona=ID). */

const qavatNomi = (n) => (n < 0 ? `${Math.abs(n)}-yer osti qavat` : `${n}-qavat`);
// Har bir qavat uchun namunaviy surat (frontend/img papkasidan)
const QAVAT_SURATI = {
  9: "img/xonalar/prezident-lyuksi.jpg", 8: "img/xonalar/deluxe-xona.jpg", 7: "img/xonalar/ikki-karavotli-xona.jpg",
  6: "img/xonalar/ikki-kishilik-xona.jpg", 5: "img/xonalar/ikki-kishilik-xona.jpg", 4: "img/xonalar/yakka-xona.jpg",
  3: "img/xonalar/oilaviy-xona.jpg", 2: "img/xonalar/moslashgan-xona.jpg", 1: "img/lobbi/lobbi-resepshn.jpg",
  "-1": "img/avtoturargoh/yopiq-avtoturargoh.jpg", "-2": "img/avtoturargoh/yopiq-avtoturargoh.jpg",
};
let qavatlar = [];

function qavatniKorsat(n, fokus = false) {
  const q = qavatlar.find((x) => x.floor === n);
  if (!q) return;
  document.querySelectorAll("[data-qavat]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.qavat) === n)));
  const xonalar = q.room_types.length
    ? `<h3 class="izoh">Shu qavatdagi xonalar</h3><div class="qavat-xonalar">${q.room_types.map((x) =>
        `<a class="qavat-xona" href="xonalar.html?xona=${x.id}"><span>${esc(x.name)}</span><b>$${x.price} / kecha</b></a>`).join("")}</div>`
    : "";
  const surat = QAVAT_SURATI[n] ? `<img class="qavat-surat" src="${QAVAT_SURATI[n]}" alt="${esc(q.title)} (namunaviy surat)" width="800" height="533">` : "";
  $("qavatPanel").innerHTML = `
    ${surat}
    <h2 tabindex="-1" id="qavatSarlavha">${esc(qavatNomi(n))}</h2>
    <p class="qavat-turi">${esc(q.title)}</p>
    <p>${esc(q.what)}</p>
    ${xonalar}`;
  if (fokus && window.matchMedia("(max-width: 960px)").matches) $("qavatSarlavha").focus();   // telefonda panelga o'tamiz
}

$("qavatlar").addEventListener("click", (e) => {
  const b = e.target.closest("[data-qavat]");
  if (b) qavatniKorsat(Number(b.dataset.qavat), true);
});

mehmonxona().then((h) => {
  qavatlar = h.floors;
  // Yuqoridan pastga: 9 ... 1, so'ng yer chizig'i va yer osti qavatlar
  $("qavatlar").innerHTML = qavatlar.map((q) => `
    ${q.floor === -1 ? '<li class="yer" aria-hidden="true"></li>' : ""}
    <li class="${q.floor < 0 ? "yer-osti" : ""}">
      <button type="button" class="qavat-tugma" data-qavat="${q.floor}" aria-pressed="false">
        <b>${q.floor < 0 ? "−" + Math.abs(q.floor) : q.floor}</b><span>${esc(q.title)}</span>
      </button>
    </li>`).join("");
  qavatniKorsat(1);

  const k = h.entrance;
  $("kirish").innerHTML = [["Favvora", k.fountain], ["Kirish", k.canopy], ["Valet", k.valet], ["Valet narxi", k.valet_price]]
    .map(([t, m]) => `<li><span><b>${esc(t)}</b>${esc(m)}</span></li>`).join("");

  const b = h.balcony_view;
  $("balkonIzoh").textContent = `Balkonli xonalar ${b.direction} tomonga qaraydi.`;
  $("balkon").innerHTML = [["Chap tomonda", b.left], ["O'ng tomonda", b.right], ["Eslatma", b.note]]
    .map(([t, m]) => `<li><span><b>${esc(t)}</b>${esc(m)}</span></li>`).join("");
}).catch((err) => {
  $("qavatPanel").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
});
