/* funksiyalar/uygotish.mjs — Render'dagi serverni uxlatmaslik uchun rejali (scheduled) Netlify funksiyasi.

   Muammo: bepul Render serveri 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi so'rov 30–50 soniya kutadi.
   Yechim: Netlify shu funksiyani har 10 daqiqada o'zi ishga tushiradi, u esa /api/health ga so'rov yuboradi.

   Faqat kunduzi ishlaydi: 06:40–23:00 (Toshkent vaqti). Sabab: Render'ning bepul tarifida bir oyda
   hamma bepul serverlar uchun jami 750 soat bor. Serverni 24 soat ushlab tursak, boshqa loyihalarga
   (masalan, IpakYo'li) vaqt qolmaydi. Kechasi birinchi kirgan odam bir oz kutadi — sayt buni o'zi aytadi.

   Jadval UTC vaqtida yoziladi: Toshkent = UTC + 5 soat. Pastdagi jadval ma'nosi:
   UTC 01:00–17:50 orasida har 10 daqiqada = Toshkentda 06:00–22:50. Lekin 06:00–06:30 dagi chaqiruvlar hech
   narsa qilmaydi: birinchi so'rov 06:40 da ketadi. Server uyg'onishiga 30–50 soniya kerak, shuning uchun
   soat 07:00 da kelgan birinchi mehmon kutmaydi. Qo'shimcha sarf: kuniga 20 daqiqa (oyiga ~10 soat). */

const SERVER = "https://silkroad-grand.onrender.com/api/health";

export default async () => {
  const hozir = new Date();
  if (hozir.getUTCHours() === 1 && hozir.getUTCMinutes() < 40) return new Response("hali erta");   // 06:00–06:39 Toshkent
  const boshlandi = Date.now();
  try {
    const javob = await fetch(SERVER, { signal: AbortSignal.timeout(25000) });
    console.log(`Server javobi: ${javob.status}, ${Date.now() - boshlandi} ms`);
  } catch (xato) {
    // Server uyg'onayotgan bo'lsa 25 soniyadan oshishi mumkin — so'rov baribir uni uyg'otadi.
    console.log(`Server javob bermadi (${Date.now() - boshlandi} ms): ${xato.message}`);
  }
  return new Response("ok");
};

export const config = { schedule: "*/10 1-17 * * *" };
