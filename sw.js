// Street Radar: la pagina arriva sempre fresca dalla rete (copia di riserva se sei offline),
// il motore della mappa (versione fissa) resta in cache per aprire più in fretta.
const C = 'street-radar-v3';
const SHELL = ['./', './index.html', './manifest.webmanifest', './icon-192.png', './icon-512.png', './apple-touch-icon.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(C).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  const put = res => { if (res.ok) { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; };
  if (u.origin === location.origin) {
    e.respondWith(fetch(r).then(put).catch(() => caches.match(r).then(m => m || caches.match('./index.html'))));
  } else if (u.hostname === 'unpkg.com' && u.pathname.includes('maplibre-gl@4.7.1')) {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(put)));
  }
});
