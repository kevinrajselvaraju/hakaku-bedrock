// Caches the page shell for weak signal. Network first, so a new deploy is picked up at once.
// API calls are cross-origin or POST and are never cached: nothing the user types is stored.
var CACHE = 'hakaku-shell-v2';
var SHELL = ['./', 'index.html', 'manifest.webmanifest', 'assets/logo.svg', 'assets/fonts/ubuntu-latin-400-normal.woff2', 'assets/fonts/ubuntu-latin-700-normal.woff2', 'assets/icon-192.png'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(CACHE).then(function (c) { return c.addAll(SHELL); }).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (keys) {
    return Promise.all(keys.filter(function (k) { return k !== CACHE; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

self.addEventListener('fetch', function (e) {
  var url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== self.location.origin || url.search) return;
  e.respondWith(fetch(e.request).then(function (r) {
    if (r.ok) { var copy = r.clone(); caches.open(CACHE).then(function (c) { c.put(e.request, copy); }); }
    return r;
  }).catch(function () {
    return caches.match(e.request).then(function (hit) { return hit || Response.error(); });
  }));
});
