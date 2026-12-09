/* qulayliklar.js — Qulayliklar sahifasi (qulayliklar.html): fitnes zallari va xizmatlar guruhlari.
   Ma'lumot: GET /api/hotel -> fitness ({zones, rules}), facilities ([{group, items}]). */

mehmonxona().then((h) => {
  const f = h.fitness;
  if (f) {
    $("fitnesIzoh").textContent = `${f.floor}-qavatda ayollar va erkaklar uchun alohida fitnes zallari: har kuni ${f.hours}, ${f.price.toLowerCase()}.`;
    $("fitnes").innerHTML = f.zones.map((z) => `
      <article class="fitnes-karta fitnes-${esc(z.key)}">
        <div class="fitnes-bosh"><span class="fitnes-belgi" aria-hidden="true">${esc(z.icon)}</span>
          <div><h3>${esc(z.title)}</h3><p class="izoh">${esc(z.for)} · ${z.area_m2} m²</p></div></div>
        ${(z.photos || []).length ? `<div class="fitnes-suratlar">${z.photos.map((p) => `
          <figure><img src="${esc(kichikSurat(p.src, 640))}" alt="${esc(p.caption)}" loading="lazy" decoding="async" width="640" height="427">
            <figcaption>${esc(p.caption)}</figcaption></figure>`).join("")}</div>` : ""}
        <h4>Jihozlar</h4>
        <ul>${z.equipment.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
        <h4>Qulayliklar</h4>
        <ul>${z.extras.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
      </article>`).join("");
    $("fitnesQoida").innerHTML = f.rules.map((r) => `<li>${esc(r)}</li>`).join("");
  }
  $("qulayliklar").innerHTML = h.facilities.map((g) => `
    <section class="qulaylik">
      <h3>${esc(g.group)}</h3>
      <ul>${g.items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>
    </section>`).join("");
}).catch((err) => {
  $("qulayliklar").innerHTML = `<p class="xabar xato" data-nosnippet>${esc(err.message)}</p>`;
});
