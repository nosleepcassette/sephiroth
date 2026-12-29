// Keeps a copy on the phone, so it works on the bus.
const CACHE = "sefirot-VERSION";
const FILES = ["./", "index.html", "style.css", "app.js", "data.json", "manifest.json", "icon.svg", "touch.png", "VT323.ttf"];
self.addEventListener("install", e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys()
  .then(keys => Promise.all(keys.filter(k => k.startsWith("sefirot-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => {
  if (e.request.method === "GET") e.respondWith(caches.match(e.request, { ignoreSearch: true }).then(hit => hit || fetch(e.request)));
});
