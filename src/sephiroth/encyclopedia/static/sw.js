// Keeps a copy of every article on the phone. Pictures have their own store, so an edit doesn't download them again.
const CACHE = "mysticism-VERSION", PICTURES = "mysticism-pictures", FILES = "FILES";
self.addEventListener("install", e => e.waitUntil(caches.open(CACHE)
  .then(c => c.addAll(FILES.filter(f => !f.startsWith("images/")))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys()
  .then(keys => Promise.all(keys.filter(k => k.startsWith("mysticism-") && k !== CACHE && k !== PICTURES).map(k => caches.delete(k))))
  .then(() => self.clients.claim())
  .then(pictures)));
// A few at a time. One that fails is fetched when you open its card.
async function pictures() {
  const c = await caches.open(PICTURES);
  const missing = [];
  for (const f of FILES) if (f.startsWith("images/") && !await c.match(f)) missing.push(f);
  for (let i = 0; i < missing.length; i += 6) await Promise.all(missing.slice(i, i + 6).map(f => c.add(f).catch(() => {})));
}
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || !e.request.url.startsWith(self.registration.scope)) return;
  const store = e.request.url.includes("/images/") ? PICTURES : CACHE;
  e.respondWith(caches.open(store).then(c => c.match(e.request, { ignoreSearch: true })).then(hit => hit || fetch(e.request)));
});
