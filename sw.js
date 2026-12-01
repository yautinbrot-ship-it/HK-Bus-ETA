const CACHE_NAME = 'hk-bus-eta-v6-1';
const ASSETS_TO_CACHE = [
  './',
  './index.html',
  './manifest.json',
  './privacy.html'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(ASSETS_TO_CACHE))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  if (event.request.method !== 'GET') return;
  const url = event.request.url;
  // 實時到站 API 與地圖圖磚永遠優先連網獲取最新數據
  if (url.includes('data.etabus.gov.hk') || url.includes('rt.data.gov.hk') || url.includes('tile.openstreetmap.org') || url.includes('geodata.gov.hk')) {
    event.respondWith(fetch(event.request).catch(() => caches.match(event.request)));
    return;
  }
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});
