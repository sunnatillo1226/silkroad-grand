// sayt_testi.js — saytni HAQIQIY brauzerda (Playwright, Chromium) sinaydi: 3 o'lchamda (telefon, planshet, kompyuter).
//   1) Har bir sahifa: JavaScript xatosi yo'qligi, sahifa ekrandan gorizontal toshib chiqmasligi, suratlar fayli bo'sh emasligi.
//   2) Asosiy jarayonlar: qidiruv -> xonalar -> xona oynasi -> bron -> Bronlarim (ko'rish, o'zgartirish, bekor qilish),
//      AI qidiruv, filtrlar, saralash, Bino qavatlari, Suratlar (katta ko'rish), menyu, AI chat, admin panel.
//   3) Qurilmalar: 320px telefon va 1366px noutbukda toshmaslik, «Bron qilish» tor ekranda, chat tugmasi, pastki
//      matnni suzuvchi tugmalar to'smasligi, xarita serversiz yuklanishi, kichraytirilgan suratlar, AI qidiruv teglari.
// Ishga tushirish (backend va sayt lokal ishlab turganda: main.py ni Run qiling yoki 8000 va 5500 portlarni yoqing):
//   cd frontend/tests
//   npm install playwright && npx playwright install chromium
//   node sayt_testi.js                      (admin tekshiruvi uchun: ADMIN_KEY=kalit node sayt_testi.js)
// Diqqat: test bazaga sinov bronini yozadi (keyin bekor qiladi) — internetdagi saytda emas, lokalda ishlating.
const { chromium } = require("playwright");
const BASE = process.env.SAYT || "http://127.0.0.1:5500/";
const ADMIN_KEY = process.env.ADMIN_KEY || "";
const SAHIFALAR = ["index", "xonalar", "bino", "kutib-olish", "qulayliklar", "suratlar", "manzil", "qoidalar", "bronlarim", "admin", "404"];
const OLCHAMLAR = [[390, 844], [820, 1180], [1440, 900]];
let fails = 0;
const ok = (name, cond, extra = "") => { console.log((cond ? "OK   " : "XATO ") + name + (extra ? " — " + extra : "")); if (!cond) fails++; };

async function sahifalarniTekshir(browser, W, H) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H } });
  for (const s of SAHIFALAR) {
    const page = await ctx.newPage();
    const xatolar = [];
    page.on("pageerror", (e) => xatolar.push(e.message));
    await page.goto(BASE + s + ".html", { waitUntil: "networkidle" });
    const toshish = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    ok(`${W}px ${s}: xatosiz, ekrandan toshmaydi`, !xatolar.length && toshish <= 1, xatolar.join(" | ") || (toshish > 1 ? toshish + "px" : ""));
    if (W === OLCHAMLAR[OLCHAMLAR.length - 1][0]) {
      // Sahifadagi har bir surat (yuqoridagi va pastdagi, kechiktirib yuklanadiganlar ham) fayli bor va bo'sh emas
      const manzillar = [...new Set(await page.$$eval("img[src]", (r) => r.map((i) => i.src).filter((u) => u.startsWith("http"))))];
      const buzuq = [];
      for (const u of manzillar) {
        const javob = await page.request.get(u);
        if (!javob.ok() || (await javob.body()).length < 100) buzuq.push(u.replace(BASE, "") + " → " + javob.status());
      }
      ok(`${s}: ${manzillar.length} ta surat fayli joyida va bo'sh emas`, !buzuq.length, buzuq.slice(0, 3).join(", "));
    }
    await page.close();
  }
  await ctx.close();
}

async function jarayonlar(browser, W, H) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H } });
  const page = await ctx.newPage();
  const errs = [];
  page.on("pageerror", (e) => errs.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" && !/401/.test(m.text())) errs.push(m.text()); });   // 401 — ataylab noto'g'ri admin kaliti
  page.on("dialog", (d) => d.accept());

  // 1) Bosh sahifa qidiruvi -> Xonalar
  await page.goto(BASE + "index.html", { waitUntil: "networkidle" });
  ok(`${W}px bosh: 4 ta mashhur xona`, (await page.locator("#tanlangan .xona").count()) === 4);
  ok(`${W}px bosh: faktlar chizildi`, (await page.locator("#faktlar dt").count()) === 7);   // 7 ta fakt, "Joylashuv" bilan
  await page.selectOption("#mehmon", "3");
  await page.click("#qidiruv button[type=submit]");
  await page.waitForURL(/xonalar\.html\?/);
  await page.waitForSelector("#xonaRoyxat .xona");
  const n = await page.locator("#xonaRoyxat .xona").count();
  ok(`${W}px xonalar: sana bo'yicha natija (3 kishilik)`, n >= 3 && n < 8, n + " ta");
  ok(`${W}px xonalar: bo'sh xona belgisi`, (await page.locator(".xona-holat").count()) > 0);
  ok(`${W}px xonalar: sarlavha`, /Tanlangan sanalar/.test(await page.textContent("#natijaSarlavha")));
  // saralash
  await page.selectOption("#saralash", "arzon");
  const narxlar = await page.$$eval("#xonaRoyxat .narx", (els) => els.map((e) => parseInt(e.textContent.replace(/\D/g, ""))));
  ok(`${W}px xonalar: arzon bo'yicha saralash`, narxlar.every((v, i) => i === 0 || narxlar[i - 1] <= v), narxlar.join(","));
  // Kimlar uchun
  await page.click('[data-kim="family"]');
  await page.waitForTimeout(800);
  ok(`${W}px xonalar: 'Oilalar' filtri`, (await page.locator('[data-kim="family"][aria-pressed="true"]').count()) === 1 && !(await page.isHidden("#kimIzoh")));
  await page.click("#fTozala");
  await page.waitForTimeout(800);
  ok(`${W}px xonalar: tozalash -> 8 xona`, (await page.locator("#xonaRoyxat .xona").count()) === 8);
  ok(`${W}px xonalar: AI natija qutisi yashirin`, await page.isHidden("#aiTushundi"));

  // 2) AI qidiruv
  await page.fill("#aiMatn", "oilam bilan 4 kishi, balkonli, 160$ gacha");
  await page.click("#aiForma button");
  await page.waitForSelector("#aiTushundi:not([hidden])");
  ok(`${W}px AI qidiruv: tushungan filtrlar`, /4 kishi/.test(await page.textContent("#aiTushundi")), (await page.textContent("#aiTushundi")).slice(0, 80));

  // 3) Xona oynasi va bron
  await page.goto(BASE + "xonalar.html?kirish=2027-04-10&chiqish=2027-04-13&mehmon=2", { waitUntil: "networkidle" });
  await page.click("#xonaRoyxat .xona >> nth=1 >> h3 a");
  await page.waitForSelector("#xonaOynasi[open]");
  ok(`${W}px oyna: ochildi va manzilda ?xona=`, /xona=\d+/.test(page.url()));
  ok(`${W}px oyna: suratlar (kichik rasmlar)`, (await page.locator("#oynaKichik button").count()) >= 2);
  ok(`${W}px oyna: jami narx 3 kecha`, /3 kecha/.test(await page.textContent("#kechaMatn")), await page.textContent("#kechaMatn"));
  // noto'g'ri hujjat
  await page.fill('#bronForma [name=guest_name]', "Sinov Mehmon");
  await page.fill('#bronForma [name=guest_email]', "sinov@example.com");
  await page.click("#bronForma button[type=submit]");
  ok(`${W}px bron: telefon majburiy`, /Telefon raqamini yozing/.test(await page.textContent("#bronXabar")));
  await page.fill('#bronForma [name=guest_phone]', "+998 90 123 45 67");
  await page.fill('#bronForma [name=doc_number]', "12");
  await page.click("#bronForma button[type=submit]");
  ok(`${W}px bron: noto'g'ri pasport xabari`, /Pasport raqami/.test(await page.textContent("#bronXabar")));
  await page.fill('#bronForma [name=doc_number]', "ab1234567");
  ok(`${W}px bron: hujjat raqami kattalashdi`, (await page.inputValue('#bronForma [name=doc_number]')) === "AB1234567");
  await page.check('#bronForma [name=is_couple]');
  ok(`${W}px bron: er-xotin -> guvohnoma maydoni`, await page.isVisible("#guvohnomaQuti"));
  await page.click("#bronForma button[type=submit]");
  ok(`${W}px bron: guvohnoma talab qilinadi`, /Nikoh guvohnomasi/.test(await page.textContent("#bronXabar")));
  await page.fill('#bronForma [name=marriage_cert_number]', "I-TN 123456");
  await page.click("#bronForma button[type=submit]");
  await page.waitForSelector("#bronXabar.yaxshi", { timeout: 15000 });
  const kod = (await page.textContent("#bronXabar")).match(/SR-\d{4}-\d+/)?.[0];
  ok(`${W}px bron: tasdiqlandi, kod berildi`, !!kod, kod);
  await page.keyboard.press("Escape");
  ok(`${W}px oyna: Esc bilan yopildi`, (await page.locator("#xonaOynasi[open]").count()) === 0);
  // Bir xonaning barcha nusxalarini band qilish shart emas — qo'sh bron tekshiruvi backend testlarida

  // 4) Bronlarim
  await page.click('a[href="bronlarim.html"] >> nth=0').catch(async () => { await page.goto(BASE + "bronlarim.html"); });
  if (!page.url().includes("bronlarim")) await page.goto(BASE + "bronlarim.html");
  await page.waitForLoadState("networkidle");
  ok(`${W}px bronlarim: email va kod o'zi to'ldirildi`, (await page.inputValue("#bKod")) === kod);
  await page.click("#bronForma button");
  await page.waitForSelector(".bron");
  ok(`${W}px bronlarim: bron ko'rindi`, /Tasdiqlangan/.test(await page.textContent(".bron")));
  await page.waitForSelector(".bron-qr:not([hidden]) .qr-tugmalar");
  ok(`${W}px bronlarim: QR-kodni saqlash tugmalari (3 ta)`, (await page.locator(".qr-tugmalar button").count()) === 3);
  const [png] = await Promise.all([page.waitForEvent("download"), page.click("[data-qr-png]")]);
  ok(`${W}px bronlarim: QR-kod rasm qilib yuklandi`, png.suggestedFilename() === `bron-${kod}.png`, png.suggestedFilename());
  const [ics] = await Promise.all([page.waitForEvent("download"), page.click("[data-qr-ics]")]);
  ok(`${W}px bronlarim: kalendar fayli (.ics)`, ics.suggestedFilename() === `bron-${kod}.ics`);
  ok(`${W}px bronlarim: shu qurilmada saqlangan bronlar ro'yxati`, (await page.textContent("#qurilmaRoyxat")).includes(kod));
  // kod yo'qolsa: email + hujjat raqami bilan tiklash
  await page.click("#kodUnutdim summary");
  await page.fill("#tEmail", "sinov@example.com");
  await page.fill("#tHujjat", "ab1234567");
  await page.click("#tiklashForma button");
  await page.waitForTimeout(1500);
  ok(`${W}px bronlarim: kod email + hujjat bilan tiklandi`, (await page.textContent("#bronNatija")).includes(kod));
  await page.click("[data-ochish]");
  await page.fill(".ozgartirish [name=check_out]", "2027-04-14");
  await page.fill(".ozgartirish [name=guest_phone]", "+998 93 555 66 77");
  await page.click(".ozgartirish button[type=submit]");
  await page.waitForTimeout(1500);
  ok(`${W}px bronlarim: o'zgartirildi (4 kecha narxi)`, /14-aprel/.test(await page.textContent(".bron")), (await page.textContent(".bron-malumot")).replace(/\s+/g, " "));
  ok(`${W}px bronlarim: telefon tahrirlandi`, (await page.textContent(".bron-aloqa")).includes("+998 93 555 66 77"));
  await page.click("[data-bekor]");
  await page.waitForTimeout(1500);
  ok(`${W}px bronlarim: bekor qilindi`, /Bekor qilingan/.test(await page.textContent(".bron")));

  // 5) Suratlar: katta ko'rish
  await page.goto(BASE + "suratlar.html", { waitUntil: "networkidle" });
  ok(`${W}px suratlar: 9 bo'lim`, (await page.locator("#tablar [role=tab]").count()) === 9);
  await page.click('#tablar [data-bolim="Lobby"]');
  ok(`${W}px suratlar: Lobby suratlari`, (await page.locator("#galereya button").count()) >= 3);
  await page.click("#galereya button >> nth=0");
  await page.waitForSelector("#korgich[open]");
  const birinchi = await page.getAttribute("#korgichSurat", "src");
  await page.keyboard.press("ArrowRight");
  ok(`${W}px suratlar: o'ng strelka keyingi surat`, (await page.getAttribute("#korgichSurat", "src")) !== birinchi);
  await page.keyboard.press("Escape");
  ok(`${W}px suratlar: Esc yopdi`, (await page.locator("#korgich[open]").count()) === 0);

  // 6) Bino: qavat bosish
  await page.goto(BASE + "bino.html", { waitUntil: "networkidle" });
  ok(`${W}px bino: 11 qavat tugmasi`, (await page.locator("[data-qavat]").count()) === 11);
  await page.click('[data-qavat="9"]');
  ok(`${W}px bino: 9-qavat Prezident lyuksi havolasi`, /Prezident/.test(await page.textContent("#qavatPanel")) && (await page.locator('#qavatPanel a[href="xonalar.html?xona=8"]').count()) === 1);
  await page.click('#qavatPanel a[href="xonalar.html?xona=8"]');
  await page.waitForSelector("#xonaOynasi[open]");
  ok(`${W}px bino -> xonalar: Prezident oynasi ochildi`, /Prezident/.test(await page.textContent("#oynaSarlavha")));

  // 7) Menyu (telefonda) va chat
  await page.goto(BASE + "qoidalar.html", { waitUntil: "networkidle" });
  ok(`${W}px qoidalar: 4 hujjat va shartlar`, (await page.locator(".hujjat").count()) === 4 && (await page.locator("#shartlar div").count()) >= 4);
  if (W <= 1180) {
    await page.click("#menyuTugma");
    await page.waitForTimeout(400);
    ok(`${W}px menyu: ochildi`, await page.isVisible('#menyu a[href="manzil.html"]'));
    await page.click('#menyu a[href="manzil.html"]');
    await page.waitForURL(/manzil/);
  } else {
    await page.click('#menyu a[href="manzil.html"]');
  }
  await page.waitForLoadState("networkidle");
  ok(`${W}px manzil: xarita va masofalar`, (await page.getAttribute("#xarita", "src")).includes("openstreetmap") && (await page.locator("#masofalar li").count()) === 5);
  await page.click("#chatTugma");
  await page.fill("#chatMatn", "Nonushta bormi?");
  await page.click("#chatForma button");
  await page.waitForFunction(() => document.querySelectorAll(".pufak.bot").length >= 2 && !/Yozmoqda/.test(document.querySelector(".pufak.bot:last-child")?.textContent || ""), null, { timeout: 15000 });
  ok(`${W}px chat: javob keldi`, /nonushta/i.test(await page.textContent("#chatLog")));

  // 8) Admin
  await page.goto(BASE + "admin.html", { waitUntil: "networkidle" });
  await page.fill("#adminKalit", "notogri");
  await page.click("#kirishForma button");
  await page.waitForSelector("#kirishXato:not([hidden])");
  ok(`${W}px admin: noto'g'ri kalit rad etildi`, /noto'g'ri/.test(await page.textContent("#kirishXato")));
  if (ADMIN_KEY) {
    await page.fill("#adminKalit", ADMIN_KEY);
    await page.click("#kirishForma button");
    await page.waitForSelector("#panel:not([hidden])");
    ok(`${W}px admin: statistika`, (await page.locator(".stat").count()) === 4 && (await page.locator("#bronQatorlar tr").count()) >= 1);
    // Mehmonlar bazasi -> Excel (.xlsx): haqiqiy zip ("PK") bo'lishi va nomi .xlsx bilan tugashi kerak
    const [yuklash] = await Promise.all([page.waitForEvent("download"), page.click("#mehmonCsv")]);
    const yol = await yuklash.path();
    const bayt = require("fs").readFileSync(yol);
    ok(`${W}px admin: mehmonlar Excel (.xlsx) fayli`, /\.xlsx$/.test(yuklash.suggestedFilename()) && bayt.slice(0, 2).toString() === "PK" && bayt.length > 1500);
  }

  ok(`${W}px: JavaScript xatolari yo'q`, errs.length === 0, errs.join(" | "));
  await ctx.close();
}

// 3) Telefon va noutbukka xos joylar: eng tor telefon (320px), tugmalar bir-birini to'smasligi, chat, xarita
async function qurilmalar(browser) {
  // 320px (eng tor telefon) va 1366px (eng ko'p tarqalgan noutbuk): hech bir sahifa yon tomonga toshmaydi
  for (const [W, H] of [[320, 640], [1366, 768]]) {
    const ctx = await browser.newContext({ viewport: { width: W, height: H } });
    const page = await ctx.newPage();
    const toshgan = [];
    for (const s of SAHIFALAR) {
      await page.goto(BASE + s + ".html", { waitUntil: "networkidle" });
      const t = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      if (t > 1) toshgan.push(`${s} (${t}px)`);
    }
    ok(`${W}px: 11 ta sahifaning birortasi ham yon tomonga toshmaydi`, !toshgan.length, toshgan.join(", "));
    await ctx.close();
  }

  // Tor telefonlarda «Bron qilish»: 360px da tepada (logotip va menyu tugmasiga tegmay, bir qatorda), 320px da menyu ichida
  for (const W of [320, 360]) {
    const ctx = await browser.newContext({ viewport: { width: W, height: 700 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "index.html", { waitUntil: "networkidle" });
    const o = await page.evaluate(() => {
      const r = (s) => document.querySelector(s).getBoundingClientRect();
      return { cta: r(".yuqori-cta"), logo: r(".logo"), menyu: r(".menyu-tugma") };
    });
    if (W === 360) {
      ok("360px: «Bron qilish» tepada ko'rinadi va hech narsaga tegmaydi",
        o.cta.width > 0 && o.cta.left >= o.logo.right && o.cta.right <= o.menyu.left && o.cta.height <= 40);
    } else {
      await page.click("#menyuTugma");
      await page.waitForTimeout(400);                                     // menyu ochilish animatsiyasi
      ok("320px: «Bron qilish» menyu ichida bor", await page.locator("#menyu .menyu-cta").isVisible());
    }
    await ctx.close();
  }

  // Telefon: chat tugmasi belgisi doira markazida; sahifa oxirida pastki havolalarni suzuvchi tugmalar to'smaydi
  {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "xonalar.html", { waitUntil: "networkidle" });
    const farq = await page.evaluate(() => {
      const t = document.querySelector(".chat-tugma").getBoundingClientRect(), i = document.querySelector(".chat-tugma .i").getBoundingClientRect();
      return Math.abs((t.left + t.width / 2) - (i.left + i.width / 2));
    });
    ok("390px: chat tugmasi belgisi doira markazida", farq <= 2, farq + "px");
    for (let i = 0; i < 4; i++) {                                         // pastdagi suratlar yuklanib sahifa uzayadi — oxirigacha tushamiz
      await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
      await page.waitForTimeout(300);
    }
    const tosilgan = await page.evaluate(() => {
      const tugmalar = [...document.querySelectorAll(".chat-tugma, .tepaga.korinadi")].map((b) => b.getBoundingClientRect());
      return [...document.querySelectorAll(".pastki-izoh a, .pastki-izoh p")].some((el) => {
        const r = el.getBoundingClientRect();
        return tugmalar.some((b) => r.bottom > b.top && r.top < b.bottom && r.right > b.left && r.left < b.right);
      });
    });
    ok("390px: sahifa oxirida pastki matnni ↑ va chat tugmalari to'smaydi", !tosilgan);
    await page.click(".chat-tugma");
    const yopish = await page.evaluate(() => document.querySelector("#chatYopish").getBoundingClientRect().top);
    ok("390px: chat oynasi ochilganda sarlavhadagi yopish tugmasi ekranda", yopish >= 0 && yopish < 120, yopish + "px");
    await ctx.close();
  }

  // Manzil: xarita server javobini kutmaydi (API so'rovlari ataylab to'silganda ham xarita manzili tayyor)
  {
    const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
    const page = await ctx.newPage();
    await page.route(/\/api\//, (r) => r.abort());
    await page.goto(BASE + "manzil.html", { waitUntil: "domcontentloaded" });
    ok("manzil: xarita server javobisiz ham darhol yuklanadi", /openstreetmap\.org\/export\/embed/.test(await page.getAttribute("#xarita", "src") || ""));
    await ctx.close();
  }

  // Kutib olish: suratlar kichraytirilgan (Netlify ?w=) holda so'raladi
  {
    const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "kutib-olish.html", { waitUntil: "networkidle" });
    const srclar = await page.$$eval("#bosqichlar img", (r) => r.map((i) => i.getAttribute("src")));
    ok("kutib olish: 5 ta bosqich surati kichraytirilgan holda", srclar.length === 5 && srclar.every((s) => /\?w=\d+$/.test(s)), srclar[0]);
    await ctx.close();
  }

  // Xonalar: «Kimlar uchun?» tanlangandan keyin AI qidiruv — tanlov tozalanadi, sabablar o'zbekcha («ish-stoli» emas)
  {
    const ctx = await browser.newContext({ viewport: { width: 1366, height: 768 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "xonalar.html", { waitUntil: "networkidle" });
    await page.click('#kimUchun [data-kim="family"]');
    await page.waitForTimeout(500);
    await page.fill("#aiMatn", "yolg'iz o'zim, ish stoli kerak");
    await page.press("#aiMatn", "Enter");
    await page.waitForSelector("#aiTushundi:not([hidden])");
    await page.waitForTimeout(300);
    const yongan = await page.$$eval('#kimUchun [aria-pressed="true"]', (r) => r.map((b) => b.dataset.kim));
    ok("xonalar: AI qidiruvdan keyin «Kimlar uchun?» tanlovi tozalanadi", yongan.length === 1 && yongan[0] === "", yongan.join(","));
    const teglar = await page.$$eval("#xonaRoyxat .chip, #aiTushundi .chip", (r) => r.map((c) => c.textContent.trim()));
    ok("xonalar: AI sabablari o'zbekcha («Ish stoli»), texnik kalit emas",
      teglar.includes("Ish stoli") && !teglar.some((t) => /^[a-z]+-[a-z]+$/.test(t)), teglar.slice(0, 6).join(" | "));
    await ctx.close();
  }
}

(async () => {
  const browser = await chromium.launch();
  for (const [W, H] of OLCHAMLAR) {
    await sahifalarniTekshir(browser, W, H);
    await jarayonlar(browser, W, H);
  }
  await qurilmalar(browser);
  await browser.close();
  console.log(fails ? `\n${fails} ta XATO` : "\nHAMMASI OK");
  process.exit(fails ? 1 : 0);
})();
