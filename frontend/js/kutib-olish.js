/* kutib-olish.js — Kutib olish sahifasi (kutib-olish.html): 5 bosqich (suratlar bilan), valet xizmati, xodimlar formasi.
   Ma'lumot: GET /api/hotel -> welcome, entrance, staff. */

const VALET = [
  ["Mashinada kelasiz", "Eshik oldiga to'xtaysiz, valet xodimi sizni kutib oladi."],
  ["Kalitni topshirasiz", "Xodim raqamli kvitansiya beradi va mashinani yer osti avtoturargohga olib boradi."],
  ["Mashina tayyor", "Ketayotganda resepshnga ayting: 3–5 daqiqada mashina eshik oldiga keltiriladi."],
];

mehmonxona().then((h) => {
  $("bosqichlar").innerHTML = h.welcome.steps.map((s) => `
    <li>
      <img src="${esc(kichikSurat(s.image, 960))}" alt="${esc(s.title)} (namunaviy surat)" width="1200" height="800" loading="lazy">
      <div class="bosqich-matn"><h3>${esc(s.title)}</h3><p>${esc(s.text)}</p></div>
    </li>`).join("");

  $("valetNarx").textContent = h.entrance.valet_price;
  $("valet").innerHTML = VALET.map(([t, m]) => `<li><b>${esc(t)}</b><span>${esc(m)}</span></li>`).join("");

  $("xodimlar").innerHTML = h.staff.map((x) => `
    <article class="xodim">
      <div class="forma-rang" title="Forma ranglari">${x.colors.map((c) => `<i style="background:${esc(c)}"></i>`).join("")}</div>
      <h3>${esc(x.role)}</h3>
      <p><b>Forma:</b> ${esc(x.uniform)}</p>
      <p class="izoh">${esc(x.does)}</p>
    </article>`).join("");
}).catch((err) => {
  $("bosqichlar").innerHTML = `<li class="xabar xato" data-nosnippet>${esc(err.message)}</li>`;
});
