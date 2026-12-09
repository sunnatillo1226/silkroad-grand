/* qulayliklar.js — Qulayliklar sahifasi (qulayliklar.html): xizmatlar guruhlari.
   Ma'lumot: GET /api/hotel -> facilities ([{group, items}]). */

mehmonxona().then((h) => {
  $("qulayliklar").innerHTML = h.facilities.map((g) => `
    <section class="qulaylik">
      <h3>${esc(g.group)}</h3>
      <ul>${g.items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>
    </section>`).join("");
}).catch((err) => {
  $("qulayliklar").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
});
