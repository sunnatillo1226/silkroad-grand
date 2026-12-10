/* xonalar.js — Xonalar sahifasi (xonalar.html): filtrlar, "Kimlar uchun?", AI qidiruv, saralash va xona oynasi.
   Manzil satridagi parametrlar: ?kirish=2026-11-01&chiqish=2026-11-03&mehmon=2&tur=deluxe&kim=couple&ai=matn&xona=5
   (bosh sahifadagi qidiruv shu parametrlar bilan keladi; ?xona=ID — shu xona oynasini darhol ochadi). */

const holat = { xonalar: [], katalog: [], kim: "", sorov: 0 };
const url = new URL(location.href);
const P = (k) => url.searchParams.get(k) || "";

// 1) Formani manzil satridan to'ldirish. Sana berilmagan bo'lsa — ertadan 2 kecha: shunda har xonada nechta bo'shligi doim ko'rinadi
const ERTAGA = isoSana(kunQosh(new Date(), 1)), INDINGA = isoSana(kunQosh(new Date(), 3));
sanalarniBogla($("fKirish"), $("fChiqish"), P("kirish") || ERTAGA, P("chiqish") || INDINGA);
$("fMehmon").value = P("mehmon");
$("fTur").value = P("tur");
holat.kim = P("kim");
if (P("ai")) { $("aiMatn").value = P("ai"); $("aiMatn").dispatchEvent(new Event("input")); }   // maydon matnga moslashsin

// 2) Natijani chizish (saralash bilan)
function chiz() {
  const tartib = $("saralash").value;
  const royxat = [...holat.xonalar];
  if (tartib === "arzon") royxat.sort((a, b) => a.price_per_night - b.price_per_night);
  if (tartib === "qimmat") royxat.sort((a, b) => b.price_per_night - a.price_per_night);
  if (tartib === "baho") royxat.sort((a, b) => (b.avg_rating || 0) - (a.avg_rating || 0));
  $("xonaRoyxat").innerHTML = royxat.map(xonaKarta).join("");
  $("bosh").hidden = royxat.length > 0;
  $("bosh").textContent = "Mos xona topilmadi. Sanani, mehmonlar sonini yoki filtrni o'zgartirib ko'ring.";
}
$("saralash").addEventListener("change", chiz);

// Manzil satrini joriy filtrlarga moslab yangilaydi (sahifani yangilasangiz yoki havolani yuborsangiz, natija saqlanadi)
function manzilniYangila(qiymatlar) {
  const yangi = new URL(location.pathname, location.origin);
  Object.entries(qiymatlar).forEach(([k, v]) => { if (v) yangi.searchParams.set(k, v); });
  history.replaceState(null, "", yangi);
}

// 3) Oddiy qidiruv (GET /api/rooms)
async function yukla() {
  const kirish = $("fKirish").value, chiqish = $("fChiqish").value;
  const sanaBor = kirish && chiqish && chiqish > kirish;
  joriySanalar = { kirish: sanaBor ? kirish : "", chiqish: sanaBor ? chiqish : "", mehmon: Number($("fMehmon").value) || 2 };
  const meniki = ++holat.sorov;                                  // eski so'rov javobi yangisining ustiga yozilmasin
  $("xonaRoyxat").innerHTML = skeletlar(6);
  $("bosh").hidden = true;
  $("aiTushundi").hidden = true;
  try {
    const xonalar = await xonalarRoyxati({
      check_in: sanaBor ? kirish : "", check_out: sanaBor ? chiqish : "",
      guests: $("fMehmon").value, room_type: $("fTur").value, suited_for: holat.kim,
    });
    if (meniki !== holat.sorov) return;
    holat.xonalar = xonalar;
    if (!holat.katalog.length && !sanaBor && !$("fMehmon").value && !$("fTur").value && !holat.kim) holat.katalog = xonalar;
    $("natijaSarlavha").textContent = sanaBor ? "Tanlangan sanalar uchun xonalar" : "Barcha xona turlari";
    $("natijaIzoh").textContent = sanaBor
      ? `${chiroyliSana(kirish)} — ${chiroyliSana(chiqish)}, ${kechalar(kirish, chiqish)} kecha. ${xonalar.length} xil xona, ${xonalar.filter((x) => x.remaining > 0).length} xilida bo'sh joy bor.`
      : `${xonalar.length} xil xona. Sanani tanlasangiz, nechta xona bo'shligini ko'rasiz.`;
    chiz();
    manzilniYangila({ kirish: sanaBor ? kirish : "", chiqish: sanaBor ? chiqish : "", mehmon: $("fMehmon").value, tur: $("fTur").value, kim: holat.kim });
  } catch (err) {
    if (meniki !== holat.sorov) return;
    $("xonaRoyxat").innerHTML = "";
    $("bosh").textContent = err.message;
    $("bosh").setAttribute("data-nosnippet", "");
    $("bosh").hidden = false;
  }
}

$("filtr").addEventListener("submit", (e) => {
  e.preventDefault();
  if ($("fKirish").value && $("fChiqish").value && $("fChiqish").value <= $("fKirish").value) {
    return xabarcha("Chiqish sanasi kirish sanasidan keyin bo'lishi kerak", true);
  }
  yukla();
});
$("fTozala").addEventListener("click", () => {
  $("filtr").reset();
  $("fKirish").value = ERTAGA;
  $("fChiqish").value = INDINGA;
  holat.kim = "";
  kimTugmalari();
  $("kimIzoh").hidden = true;
  yukla();
});

// 4) "Kimlar uchun?" tugmalari (ro'yxat /api/hotel dagi audiences dan)
let auditoriya = [];
function kimTugmalari() {
  const hammasi = [{ key: "", title: "Hammasi" }, ...auditoriya];
  $("kimUchun").innerHTML = hammasi.map((a) =>
    `<button type="button" class="chip-tugma" data-kim="${esc(a.key)}" aria-pressed="${a.key === holat.kim}">${esc(a.title)}</button>`).join("");
}
$("kimUchun").addEventListener("click", (e) => {
  const b = e.target.closest("[data-kim]");
  if (!b) return;
  holat.kim = b.dataset.kim;
  kimTugmalari();
  const izoh = auditoriya.find((a) => a.key === holat.kim)?.hint;
  $("kimIzoh").textContent = izoh || "";
  $("kimIzoh").hidden = !izoh;
  yukla();
});
mehmonxona().then((h) => { auditoriya = h.audiences || []; kimTugmalari(); }).catch(() => kimTugmalari());

// 5) AI qidiruv (POST /api/ai/recommend): oddiy gapdan filtrlarni tushunadi
async function aiQidir(matn) {
  const tugma = $("aiForma").querySelector("button");
  tugma.disabled = true; tugma.textContent = "Qidirilmoqda...";
  try {
    const body = { text: matn };
    if ($("fKirish").value && $("fChiqish").value > $("fKirish").value) { body.check_in = $("fKirish").value; body.check_out = $("fChiqish").value; }
    const data = await api("/api/ai/recommend", { method: "POST", body: JSON.stringify(body) });
    holat.xonalar = data.rooms;
    holat.kim = "";                       // «Kimlar uchun?» tanlovi endi kuchda emas — tugma ham o'chadi
    kimTugmalari();
    $("kimIzoh").hidden = true;
    $("saralash").value = "";
    chiz();
    const f = data.filters, qismlar = [];
    if (f.guests) qismlar.push(`${f.guests} kishi`);
    if (f.max_price) qismlar.push(`${f.max_price}$ gacha`);
    if (f.room_type) qismlar.push(TUR_NOMI[f.room_type] || f.room_type);
    if (f.audience) qismlar.push(auditoriya.find((a) => a.key === f.audience)?.title || f.audience);
    (f.amenities || []).forEach((a) => qismlar.push(QULAYLIK_NOMI[a] || a));
    $("aiTushundi").innerHTML = `<b>${f.source === "ai" ? "AI" : "Aqlli qidiruv"} tushundi:</b> ` +
      (qismlar.length ? qismlar.map((q) => `<span class="chip">${esc(q)}</span>`).join("") : "aniq talab topilmadi") +
      '<span class="izoh">Eng mos xonalar birinchi turibdi.</span>';
    $("aiTushundi").hidden = false;
    $("natijaSarlavha").textContent = "Siz uchun tanlangan xonalar";
    $("natijaIzoh").textContent = `"${matn}"`;
    manzilniYangila({ ai: matn, kirish: body.check_in, chiqish: body.check_out });
  } catch (err) {
    xabarcha(err.message, true);
  } finally {
    tugma.disabled = false; tugma.textContent = "Topish";
  }
}
$("aiForma").addEventListener("submit", (e) => {
  e.preventDefault();
  const matn = $("aiMatn").value.trim();
  if (matn.length >= 3) aiQidir(matn);
});

// 6) Karta bosilganda xona oynasi
kartalarniUla($("xonaRoyxat"), (id) => holat.xonalar.find((x) => x.id === id) || holat.katalog.find((x) => x.id === id));

// 7) Sahifa ochilganda
(async () => {
  if (P("ai")) await aiQidir(P("ai"));
  else await yukla();
  const xonaId = Number(P("xona"));
  if (xonaId) {
    let x = holat.xonalar.find((r) => r.id === xonaId);
    if (!x) x = (await xonalarRoyxati().catch(() => [])).find((r) => r.id === xonaId);
    if (x) xonaOynasi(x);
  }
})();
