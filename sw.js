const CACHE_NAME = 'bakery-studio-pwa-v7';
const STATIC_ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon-192.png',
  './icon-512.png',
  './Panduan%20Penggunaan%20Cake%20%26%20Bakery%20Preneur%20Studio.pdf'
];
const staticUrls = new Set(STATIC_ASSETS.map(path => new URL(path, self.registration.scope).href));
const documentUrls = new Set(['./', './index.html'].map(path => new URL(path, self.registration.scope).href));

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await cache.addAll(STATIC_ASSETS.map(path => new Request(path, { cache: 'reload' })));
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys
      .filter(key => key.startsWith('bakery-studio-pwa-') && key !== CACHE_NAME)
      .map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET') return;

  const documentUrl = new URL(request.url);
  documentUrl.search = '';
  documentUrl.hash = '';
  if (request.mode === 'navigate' && documentUrls.has(documentUrl.href)) {
    event.respondWith((async () => {
      try {
        return await fetch(request);
      } catch {
        const cache = await caches.open(CACHE_NAME);
        return (await cache.match(documentUrl.href)) || Response.error();
      }
    })());
    return;
  }

  if (!staticUrls.has(request.url) || documentUrls.has(request.url)) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE_NAME);
    return (await cache.match(request)) || fetch(request);
  })());
});
