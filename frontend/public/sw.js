importScripts('/precache.js');

const { version, urls } = self.LAMATHO_CACHE;
const KEY = 'lamatho-public-' + version;
const allowed = new Set(urls.map((path) => new URL(path, self.location.origin).href));

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(KEY).then((cache) => cache.addAll(urls)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(
    keys.filter((key) => key.startsWith('lamatho-public-') && key !== KEY).map((key) => caches.delete(key)),
  )).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (event) => {
  const request = event.request;
  const url = new URL(request.url);
  if (request.method !== 'GET' || url.origin !== self.location.origin ||
      url.pathname.startsWith('/api/') || url.pathname === '/openapi.json') return;
  if (request.mode === 'navigate') {
    event.respondWith(fetch(request).catch(() => caches.open(KEY).then((cache) => cache.match('/'))));
    return;
  }
  if (allowed.has(request.url)) {
    event.respondWith(caches.open(KEY).then(async (cache) => (await cache.match(request)) || fetch(request)));
  }
});
