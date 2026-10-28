/* admin.js — Admin panel (admin.html, faqat xodimlar uchun): statistika va barcha bronlar.
   Har so'rovda "X-Admin-Key" sarlavhasi yuboriladi. Kalit — serverdagi ADMIN_KEY (Render -> Environment). */

async function adminSorov(yol, kalit) {
  const javob = await fetch(API + yol, { headers: { "X-Admin-Key": kalit } }).catch(() => null);
  if (!javob) throw new Error("Serverga ulanib bo'lmadi");
  if (javob.status === 401) throw new Error("Admin kaliti noto'g'ri");
  if (javob.status === 503) throw new Error((await javob.json().catch(() => ({}))).detail || "Admin paneli o'chiq: serverda ADMIN_KEY sozlanmagan");
  if (!javob.ok) throw new Error("Server xatosi");
  return javob.json();
}

function ustunlar(quti, qatorlar) {
  const eng = Math.max(0, ...qatorlar.map((q) => q.qiymat));
  quti.innerHTML = qatorlar.length
    ? qatorlar.map((q) => `
      <div class="ustun-qator"><span>${esc(q.nom)}</span>
        <div><div class="ustun" style="width:${eng ? Math.max(4, (q.qiymat / eng) * 100) : 0}%;${q.rang ? "background:" + q.rang : ""}"></div></div>
        <b>${q.qiymat}</b></div>`).join("")
    : '<p class="izoh">Hozircha ma\'lumot yo\'q.</p>';
}

async function yukla(kalit) {
  const [s, bronlar] = await Promise.all([adminSorov("/api/admin/stats", kalit), adminSorov("/api/admin/bookings", kalit)]);
  const karta = (qiymat, nom) => `<div class="stat"><b>${qiymat}</b><span>${nom}</span></div>`;
  $("statistika").innerHTML =
    karta(s.confirmed_bookings, "Tasdiqlangan bronlar") + karta("$" + s.revenue, "Umumiy tushum") +
    karta(s.occupancy_percent + "%", `Bugun band (${s.occupied_now} / ${s.total_rooms} xona)`) +
    karta(s.cancelled_bookings, "Bekor qilinganlar");
  ustunlar($("xonaBoyicha"), s.bookings_by_room.map((r) => ({ nom: r.room, qiymat: r.count })));
  ustunlar($("kayfiyat"), [
    { nom: "Ijobiy", qiymat: s.sentiments.positive, rang: "#2e7d57" },
    { nom: "Neytral", qiymat: s.sentiments.neutral, rang: "#8a94a8" },
    { nom: "Salbiy", qiymat: s.sentiments.negative, rang: "#b03a48" },
  ]);
  $("bronQatorlar").innerHTML = bronlar.map((b) => `
    <tr><td>${b.id}</td><td>${esc(b.guest_name)}<br><span class="izoh">${esc(b.guest_email)}</span></td>
    <td>${esc(b.room_name)}</td><td>${b.check_in} — ${b.check_out}</td><td>$${b.total_price}</td>
    <td><span class="holat ${esc(b.status)}">${b.status === "confirmed" ? "Tasdiqlangan" : "Bekor"}</span></td></tr>`).join("")
    || '<tr><td colspan="6" class="izoh">Bronlar yo\'q</td></tr>';
}

$("kirishForma").addEventListener("submit", async (e) => {
  e.preventDefault();
  const tugma = e.target.querySelector("button");
  tugma.disabled = true;
  try {
    await yukla($("adminKalit").value);
    $("panel").hidden = false; $("kirishForma").hidden = true; $("kirishXato").hidden = true;
  } catch (err) {
    $("kirishXato").textContent = err.message; $("kirishXato").hidden = false;
  } finally {
    tugma.disabled = false;
  }
});
