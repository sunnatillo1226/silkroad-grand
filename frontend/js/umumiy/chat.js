/* umumiy/chat.js — 4-modul: AI chat oynasi (har sahifada pastki o'ng burchakda; suhbat sahifalar orasida saqlanadi).
   Tashqariga beradi: chat.och(), chat.yubor(matn) — boshqa sahifalar (masalan, bosh sahifa) chatni shu orqali ochadi.
   Kerak: yordamchi.js ($, ikon), aloqa.js (api). */

/* ============ 6) AI chat ============ */
const chat = (() => {
  const TAKLIFLAR = ["Eng arzon xona qaysi?", "Nonushta bormi?", "Check-in vaqti?", "Avtoturargoh bormi?", "Qanday hujjat kerak?", "Valet xizmati qanday?"];
  let xabarlar = [];
  try { xabarlar = JSON.parse(sessionStorage.getItem("chat") || "[]"); } catch { xabarlar = []; }
  const saqla = () => { try { sessionStorage.setItem("chat", JSON.stringify(xabarlar.slice(-20))); } catch { /* e'tiborsiz */ } };

  const tugma = document.createElement("button");
  tugma.type = "button";
  tugma.className = "chat-tugma";
  tugma.id = "chatTugma";
  tugma.innerHTML = `${ikon("chat")}<span>AI yordamchi</span>`;
  const panel = document.createElement("aside");
  panel.className = "chat-panel";
  panel.id = "chatPanel";
  panel.hidden = true;
  panel.setAttribute("aria-label", "AI yordamchi");
  panel.innerHTML = `
    <div class="chat-bosh"><strong>AI yordamchi</strong><button type="button" id="chatYopish" aria-label="Chatni yopish">&times;</button></div>
    <div class="chat-log" id="chatLog" role="log" aria-live="polite"></div>
    <div class="chat-takliflar" id="chatTakliflar"></div>
    <form class="chat-forma" id="chatForma">
      <input id="chatMatn" type="text" maxlength="500" placeholder="Savolingizni yozing..." autocomplete="off" aria-label="Savolingiz">
      <button class="btn" type="submit" aria-label="Yuborish">Yuborish</button>
    </form>`;
  document.body.append(tugma, panel);

  const log = $("chatLog");
  // Manzil so'ralganda: kichik xarita (OpenStreetMap) va Google/Yandex, "Yo'l ko'rsatish" tugmalari
  function xaritaQutisi(joy) {
    const quti = document.createElement("div");
    quti.className = "chat-xarita";
    const fr = document.createElement("iframe");
    fr.src = joy.embed; fr.title = `${joy.name} xaritada`; fr.loading = "lazy"; fr.referrerPolicy = "no-referrer";
    const manzil = document.createElement("p");
    manzil.textContent = joy.address;
    const tugmalar = document.createElement("div");
    tugmalar.className = "chat-xarita-tugmalar";
    joy.links.forEach((l) => {
      const a = document.createElement("a");
      a.href = l.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = l.title;
      tugmalar.appendChild(a);
    });
    const izoh = document.createElement("small");
    izoh.textContent = joy.note || "";
    quti.append(fr, manzil, tugmalar, izoh);
    return quti;
  }

  function pufak(rol, matn, manba, suratlar, joy) {
    const el = document.createElement("div");
    el.className = "pufak " + (rol === "user" ? "men" : "bot");
    el.textContent = matn;
    if (suratlar && suratlar.length) {
      const tor = document.createElement("div");
      tor.className = "chat-suratlar";
      suratlar.forEach((s) => {
        const a = document.createElement("a");
        a.href = s.src; a.target = "_blank"; a.rel = "noopener";
        const img = document.createElement("img");
        img.src = s.src; img.alt = s.caption || "Surat"; img.loading = "lazy";
        a.appendChild(img);
        tor.appendChild(a);
      });
      el.appendChild(tor);
    }
    if (joy && joy.embed) el.appendChild(xaritaQutisi(joy));
    if (manba) {
      const s = document.createElement("small");
      s.textContent = manba === "ai" ? "AI javobi" : "Tayyor javob";
      el.appendChild(s);
    }
    log.appendChild(el);
    log.scrollTop = log.scrollHeight;
    return el;
  }
  function takliflar(royxat) {
    const quti = $("chatTakliflar");
    quti.replaceChildren(...royxat.map((t) => { const b = document.createElement("button"); b.type = "button"; b.textContent = t; return b; }));
  }

  let band = false;
  async function yubor(matn) {
    if (band) return;
    band = true;
    pufak("user", matn);
    xabarlar.push({ role: "user", content: matn });
    const kutish = pufak("assistant", "Yozmoqda...");
    try {
      const data = await api("/api/ai/chat", { method: "POST", body: JSON.stringify({ messages: xabarlar.slice(-20).map((x) => ({ role: x.role, content: x.content.slice(0, 1000) })) }) });
      kutish.remove();
      pufak("assistant", data.answer, data.source, data.images, data.location);
      xabarlar.push({ role: "assistant", content: data.answer });
      saqla();
      if (data.suggestions && data.suggestions.length) takliflar(data.suggestions);
    } catch (err) {
      xabarlar.pop();
      kutish.textContent = err.message + " Resepshn: +998 71 000 00 00";
    } finally {
      band = false;
    }
  }

  function och() {
    panel.hidden = false;
    tugma.hidden = true;
    if (!log.children.length) {
      pufak("assistant", "Assalomu alaykum! Men mehmonxonaning AI yordamchisiman. Xona, narx, nonushta yoki xizmatlar haqida so'rang.");
      xabarlar.forEach((x) => pufak(x.role, x.content));
      takliflar(TAKLIFLAR);
    }
    $("chatMatn").focus();
  }
  function yop() { panel.hidden = true; tugma.hidden = false; tugma.focus(); }

  // Telefonda klaviatura ochilganda chat oynasi ekranning ko'rinib turgan qismiga moslashadi:
  // sarlavha va × (yopish) tugmasi tepada qoladi, yozish joyi klaviatura ustida turadi.
  const vv = window.visualViewport;
  if (vv) {
    const moslash = () => {
      const telefon = window.matchMedia("(max-width: 640px)").matches;
      panel.style.height = telefon ? `${Math.round(vv.height)}px` : "";
      panel.style.top = telefon ? `${Math.round(vv.offsetTop)}px` : "";
    };
    vv.addEventListener("resize", moslash);
    vv.addEventListener("scroll", moslash);
    moslash();
  }

  tugma.addEventListener("click", och);
  $("chatYopish").addEventListener("click", yop);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !panel.hidden) yop(); });
  $("chatForma").addEventListener("submit", (e) => {
    e.preventDefault();
    const matn = $("chatMatn").value.trim();
    if (!matn) return;
    $("chatMatn").value = "";
    yubor(matn);
  });
  $("chatTakliflar").addEventListener("click", (e) => { if (e.target.tagName === "BUTTON") yubor(e.target.textContent); });
  return { och, yubor };
})();
