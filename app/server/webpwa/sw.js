/* Ovoza xizmat ishchisi (11.18).
   Maqsad: «Bosh ekranga qoʻshish» imkoniyati va internet uzilganda sahifa ochilishi.
   Usul: avval tarmoq, boʻlmasa kesh — shunda yangi versiya hamisha koʻrinadi,
   lekin ulanish yoʻq boʻlsa ham ilova ochiladi. */
var KESH = 'ovoza-v1';
var ASOS = ['./', './manifest.webmanifest', './icon-192.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(KESH).then(function (c) {
    return c.addAll(ASOS).catch(function () {});
  }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.map(function (k) { return k === KESH ? null : caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  if (u.pathname.indexOf('/api/') >= 0) return;          /* API hech qachon keshlanmaydi */
  e.respondWith(
    fetch(e.request).then(function (r) {
      if (r && r.ok) {
        var n = r.clone();
        caches.open(KESH).then(function (c) { c.put(e.request, n).catch(function () {}); });
      }
      return r;
    }).catch(function () {
      return caches.match(e.request).then(function (c) {
        return c || caches.match('./');
      });
    })
  );
});
