/* On-set mode service worker (scope /shoots/).
   Network first for on-set pages, falling back to the copy saved on the last visit;
   the saved copy first for static files, renewed in the background. Sync requests are never cached: the page queues
   changes in browser storage and sends them when the connection returns. */
const CACHE = 'onset-v2';

self.addEventListener('install', (event) => { self.skipWaiting(); });
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.startsWith('/static/')) {
    event.respondWith(
      // The saved copy at once, a fresh one for next time: a new version is never stuck behind an old file.
      caches.open(CACHE).then((cache) => cache.match(request).then((hit) => {
        const fresh = fetch(request).then((response) => {
          if (response.ok) cache.put(request, response.clone());
          return response;
        });
        if (!hit) return fresh;
        event.waitUntil(fresh.catch(() => {}));
        return hit;
      }))
    );
    return;
  }
  if (url.pathname.startsWith('/shoots/') && url.pathname.endsWith('/on-set/')) {
    event.respondWith(
      fetch(request).then((response) => {
        if (response.ok && !response.redirected) {
          const copy = response.clone();
          caches.open(CACHE).then((cache) => cache.put(request, copy));
        }
        return response;
      }).catch(() => caches.match(request).then((hit) => hit || new Response('You are offline and this shoot was not opened on this phone yet.', { status: 503, headers: { 'Content-Type': 'text/plain; charset=utf-8' } })))
    );
  }
});
