/* bosh.js — Bosh sahifa (index.html): qidiruv formasi, mehmonlar eng yuqori baholagan xonalar, qisqa ma'lumot.
   Qidiruv formasi Xonalar sahifasiga o'tadi (xonalar.html?kirish=...&chiqish=...&mehmon=...). */

// Eski (bitta sahifali) saytdagi havolalar, masalan index.html#rooms, endi alohida sahifaga olib boradi
const ESKI_HAVOLALAR = { "#rooms": "xonalar.html", "#featured": "xonalar.html", "#building": "bino.html", "#welcome": "kutib-olish.html",
  "#staff": "kutib-olish.html", "#facilities": "qulayliklar.html", "#about": "bino.html", "#gallery": "suratlar.html", "#balcony": "bino.html",
  "#location": "manzil.html", "#documents": "qoidalar.html", "#policies": "qoidalar.html", "#mybookings": "bronlarim.html" };
if (ESKI_HAVOLALAR[location.hash]) location.replace(ESKI_HAVOLALAR[location.hash]);

// Sanalar: ertadan boshlab 2 kecha
sanalarniBogla($("kirish"), $("chiqish"), isoSana(kunQosh(new Date(), 1)), isoSana(kunQosh(new Date(), 3)));

$("qidiruv").addEventListener("submit", (e) => {
  if ($("chiqish").value <= $("kirish").value) {
    e.preventDefault();
    xabarcha("Chiqish sanasi kirish sanasidan keyin bo'lishi kerak", true);
  }
});

// Mehmonlar eng yuqori baholagan 4 xona (sharhlardagi o'rtacha baho bo'yicha): bahosi yuqori, teng bo'lsa sharhi ko'p, keyin arzoni
let barchaXonalar = [];
(async () => {
  const tor = $("tanlangan");      // ichida index.html dagi tayyor kartochkalar turadi; server javobi kelguncha shular ko'rinadi
  try {
    // Ertadan 2 kecha uchun: har kartada nechta xona bo'shligi ko'rinadi
    const kirish = isoSana(kunQosh(new Date(), 1)), chiqish = isoSana(kunQosh(new Date(), 3));
    barchaXonalar = await xonalarRoyxati({ check_in: kirish, check_out: chiqish });
    $("tanlanganIzoh").textContent = `Bo'sh xonalar soni ${chiroyliSana(kirish)} — ${chiroyliSana(chiqish)} uchun ko'rsatilgan. Boshqa sana uchun yuqoridagi qidiruvdan foydalaning.`;
    const eng = [...barchaXonalar]
      .sort((a, b) => (b.avg_rating || 0) - (a.avg_rating || 0) || b.review_count - a.review_count || a.price_per_night - b.price_per_night)
      .slice(0, 4);
    tor.innerHTML = eng.map(xonaKarta).join("");
  } catch (err) {
    // tayyor kartochkalar o'rnida qoladi; xato faqat izohda (Google tavsifiga tushmaydi)
    $("tanlanganIzoh").textContent = err.message;
    $("tanlanganIzoh").setAttribute("data-nosnippet", "");
  }
})();
kartalarniUla($("tanlangan"), (id) => barchaXonalar.find((x) => x.id === id));

// Dam olish kunlari: eng yaqin shanba-yakshanba kechalari (bugun shanba/yakshanba bo'lsa — shu hafta oxiri)
function damOlishSanalari() {
  const b = new Date(), kun = b.getDay();          // 0 — yakshanba, 6 — shanba
  if (kun === 6) return [b, kunQosh(b, 2)];
  if (kun === 0) return [b, kunQosh(b, 1)];
  const shanba = kunQosh(b, 6 - kun);
  return [shanba, kunQosh(shanba, 2)];
}
let damOlishXonalar = [];
(async () => {
  try {
    const [k, c] = damOlishSanalari().map(isoSana);
    damOlishXonalar = (await xonalarRoyxati({ check_in: k, check_out: c }))
      .filter((x) => x.remaining > 0).sort((a, b) => a.price_per_night - b.price_per_night).slice(0, 4);
    if (!damOlishXonalar.length) return;
    $("damOlish").innerHTML = damOlishXonalar.map(xonaKarta).join("");
    $("damOlishIzoh").textContent = `${chiroyliSana(k)} — ${chiroyliSana(c)}, ${kechalar(k, c)} kecha. Eng arzon bo'sh variantlar.`;
    $("damOlishHavola").href = `xonalar.html?kirish=${k}&chiqish=${c}`;
    $("damOlishBlok").hidden = false;
  } catch { /* ixtiyoriy bo'lim: server javob bermasa ko'rinmaydi */ }
})();
kartalarniUla($("damOlish"), (id) => damOlishXonalar.find((x) => x.id === id));

// Oilalar uchun: "Kimlar uchun" ro'yxatida oilalar bor xonalar
let oilaXonalar = [];
(async () => {
  try {
    oilaXonalar = (await xonalarRoyxati()).filter((x) => (x.suited_for || []).includes("family"))
      .sort((a, b) => a.price_per_night - b.price_per_night).slice(0, 4);
    if (!oilaXonalar.length) return;
    $("oila").innerHTML = oilaXonalar.map(xonaKarta).join("");
    $("oilaBlok").hidden = false;
  } catch { /* ixtiyoriy bo'lim */ }
})();
kartalarniUla($("oila"), (id) => oilaXonalar.find((x) => x.id === id));

// Qisqa ma'lumot (GET /api/hotel)
mehmonxona().then((h) => {
  const faktlar = [
    ["Toifa", `${h.stars} yulduzli mehmonxona`],
    ...(() => {
      const xiyobon = (h.distances || []).find((d) => d.place.startsWith("Amir Temur"));
      return xiyobon ? [["Joylashuv", `Amir Temur xiyobonigacha ${Math.round(xiyobon.km * 1000)} m (~3 daqiqa piyoda)`]] : [];
    })(),
    ["Bino", `${h.floors_above} qavat va ${h.floors_below} yer osti qavat, ${h.elevators} ta lift`],
    ["Xonalar", `${h.rooms_total} ta xona, ${h.room_types} xil tur`],
    ["Kirish va chiqish", `${h.check_in} dan, ${h.check_out} gacha`],
    ["Xodimlar tillari", h.languages.join(", ")],
    ["Resepshn", "kecha-kunduz ishlaydi"],
  ];
  $("faktlar").innerHTML = faktlar.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("");
}).catch(() => {});
