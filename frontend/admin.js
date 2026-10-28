/* admin.js — admin paneli mantig'i (admin.html dan ajratib olindi: xavfsizlik sarlavhasi CSP satr ichidagi skriptga ruxsat bermaydi). */
const API = window.APP_CONFIG.API_URL;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// Admin kaliti har so'rovda "X-Admin-Key" sarlavhasi bilan yuboriladi
async function adminGet(path, key) {
  const res = await fetch(API + path, { headers: { "X-Admin-Key": key } });
  if (res.status === 401) throw new Error("Admin kaliti noto'g'ri");
  if (res.status === 503) throw new Error((await res.json().catch(() => ({}))).detail || "Admin paneli o'chiq: serverda ADMIN_KEY sozlanmagan");
  if (!res.ok) throw new Error("Server xatosi");
  return res.json();
}

function bars(container, items, max) {
  container.innerHTML = items.length
    ? items.map((i) => `<div class="bar-row"><span>${esc(i.label)}</span>
        <div><div class="bar" style="width:${max ? Math.max(4, (i.value / max) * 100) : 0}%;${i.color ? "background:" + i.color : ""}"></div></div>
        <b>${i.value}</b></div>`).join("")
    : '<p class="muted">Hozircha ma\'lumot yo\'q.</p>';
}

async function load(key) {
  const [s, bookings] = await Promise.all([adminGet("/api/admin/stats", key), adminGet("/api/admin/bookings", key)]);
  const card = (v, l) => `<div class="stat"><b>${v}</b><span>${l}</span></div>`;
  $("stats").innerHTML =
    card(s.confirmed_bookings, "Tasdiqlangan bronlar") + card("$" + s.revenue, "Umumiy tushum") +
    card(s.occupancy_percent + "%", `Bugun band (${s.occupied_now}/${s.total_rooms} xona)`) +
    card(s.cancelled_bookings, "Bekor qilinganlar");

  const maxRoom = Math.max(0, ...s.bookings_by_room.map((r) => r.count));
  bars($("byRoom"), s.bookings_by_room.map((r) => ({ label: r.room, value: r.count })), maxRoom);

  const sent = s.sentiments, maxS = Math.max(sent.positive, sent.neutral, sent.negative);
  bars($("sentiments"), [
    { label: "😊 Ijobiy", value: sent.positive, color: "#2f7d4f" },
    { label: "😐 Neytral", value: sent.neutral, color: "#9aa59f" },
    { label: "😞 Salbiy", value: sent.negative, color: "#b3402f" },
  ], maxS);

  $("bookingRows").innerHTML = bookings.map((b) => `
    <tr><td>${b.id}</td><td>${esc(b.guest_name)}<br><span class="muted">${esc(b.guest_email)}</span></td>
    <td>${esc(b.room_name)}</td><td>${b.check_in} → ${b.check_out}</td><td>$${b.total_price}</td>
    <td><span class="status ${b.status}">${b.status === "confirmed" ? "Tasdiqlangan" : "Bekor"}</span></td></tr>`).join("")
    || '<tr><td colspan="6" class="muted">Bronlar yo\'q</td></tr>';
}

$("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await load($("adminKey").value);
    $("dash").hidden = false; $("loginForm").hidden = true; $("loginErr").hidden = true;
  } catch (err) {
    $("loginErr").textContent = err.message; $("loginErr").hidden = false;
  }
});
