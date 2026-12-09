/* qoidalar.js — Qoidalar sahifasi (qoidalar.html): bron uchun hujjatlar va shartlar (check-in, bekor qilish...).
   Ma'lumot: GET /api/hotel -> documents, policies, cancellation (bekor qilish jadvali). */

mehmonxona().then((h) => {
  $("hujjatIzoh").textContent = h.documents.note;
  $("hujjatlar").innerHTML = h.documents.cards.map((c) => `
    <article class="hujjat"><h3>${esc(c.title)}</h3><ul>${c.points.map((p) => `<li>${esc(p)}</li>`).join("")}</ul></article>`).join("");
  $("hujjatManba").textContent = "Manba: " + h.documents.source;
  if (h.cancellation) {
    $("bekorJadval").innerHTML = h.cancellation.rows.map((r) =>
      `<tr><td>${esc(r.when)}</td><td><span class="bekor-daraja ${esc(r.level)}">${esc(r.result)}</span></td></tr>`).join("");
    $("bekorIzoh").textContent = `${h.cancellation.how} ${h.cancellation.note}`;
  }
  $("shartlar").innerHTML = h.policies.map((p) => `<div><dt>${esc(p.title)}</dt><dd>${esc(p.text)}</dd></div>`).join("");
}).catch((err) => {
  $("hujjatlar").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
});
