/* عطر اليوم: يشتغل بدون إنترنت.
   الصفحة: من الشبكة أولاً (عشان التحديثات توصل على طول) وإذا ما فيه نت من النسخة المحفوظة.
   الأيقونات والخطوط والصور: من المحفوظ فوراً، وتتحدّث بالخلفية.
   الطقس (Open-Meteo): دائماً من الشبكة. */
const V = 'atr-v4';
const RT = V + '-rt';
const SHELL = ['./', './manifest.webmanifest', './favicon.svg', './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png'];
const CACHE_HOSTS = /^(fonts\.googleapis\.com|fonts\.gstatic\.com|upload\.wikimedia\.org|live\.staticflickr\.com)$/;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(V).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith('atr-') && k !== V && k !== RT).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);

  if (req.mode === 'navigate') {
    e.respondWith(
      fetch(req)
        .then(res => { const copy = res.clone(); caches.open(V).then(c => c.put('./', copy)); return res; })
        .catch(() => caches.match('./'))
    );
    return;
  }

  if (url.origin === location.origin || CACHE_HOSTS.test(url.hostname)) {
    e.respondWith(caches.open(RT).then(async cache => {
      const hit = await cache.match(req);
      const net = fetch(req)
        .then(res => { if (res.ok || res.type === 'opaque') cache.put(req, res.clone()); return res; })
        .catch(() => hit);
      return hit || net;
    }));
  }
});
