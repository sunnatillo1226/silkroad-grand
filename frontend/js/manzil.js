/* manzil.js — Manzil sahifasi (manzil.html): OpenStreetMap xaritasi, koordinatalar, yaqin joylargacha masofa.
   Ma'lumot: GET /api/hotel -> latitude, longitude, distances. */

mehmonxona().then((h) => {
  const kenglik = h.latitude, uzunlik = h.longitude, d = 0.006;
  $("xarita").src = `https://www.openstreetmap.org/export/embed.html?bbox=${uzunlik - d * 1.6},${kenglik - d},${uzunlik + d * 1.6},${kenglik + d}&layer=mapnik&marker=${kenglik},${uzunlik}`;
  $("xaritaHavola").href = `https://www.openstreetmap.org/?mlat=${kenglik}&mlon=${uzunlik}#map=16/${kenglik}/${uzunlik}`;
  $("koordinata").textContent = `Koordinatalar: ${kenglik.toFixed(4)}° N, ${uzunlik.toFixed(4)}° E. Masofalar to'g'ri chiziq bo'yicha hisoblangan, joy namunaviy.`;
  $("masofalar").innerHTML = h.distances.map((m) => `
    <li><span><b>${esc(m.place)}</b>${esc(m.value)}${m.note ? `<span class="izoh">${esc(m.note)}</span>` : ""}</span></li>`).join("");
}).catch((err) => {
  $("masofalar").innerHTML = `<li class="xabar xato" data-nosnippet>${esc(err.message)}</li>`;
});
