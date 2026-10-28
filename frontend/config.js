// config.js — saytning backend manzili.
// Lokal (kompyuterda) ochilganda: http://127.0.0.1:8000
// Internetda (Netlify) ochilganda: Render'dagi backend. Render'da xizmat nomini boshqacha qo'ysangiz, shu manzilni almashtiring
// (netlify.toml dagi connect-src ni ham).
const isLocal = ["localhost", "127.0.0.1", ""].includes(window.location.hostname);
window.APP_CONFIG = {
  API_URL: isLocal
    ? "http://127.0.0.1:8000"
    : "https://silkroad-grand.onrender.com",
};
