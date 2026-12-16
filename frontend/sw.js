// Caches the page shell for weak signal. Network first, so a new deploy is picked up at once;
// after 3 s without an answer the cached copy is used, so a slow connection does not stall the page.
// API calls are cross-origin or POST and are never cached: nothing the user types is stored.
var CACHE = 'hakaku-shell-v70';
var SHELL = ['./', 'index.html', 'trust.html', 'laws.html', 'how.html', 'data/laws.json', 'privacy.html', 'impact.html', 'glass.css', 'v4.css', 'theme.js', 'motion.js', 'nav.js', 'bg.js', 'intro.js', 'tour.js', 'how.js', 'layout.js', 'data/agencies.json', 'data/processes.json', 'manifest.webmanifest', 'assets/logo.svg', 'assets/favicon.svg', 'assets/favicon-32.png', 'assets/fonts/ubuntu-latin-400-normal.woff2', 'assets/fonts/ubuntu-latin-700-normal.woff2', 'assets/icon-192.png',
  'demo/work.en.json', 'demo/work.ms.json', 'demo/gig.en.json', 'demo/gig.ms.json', 'demo/renting.en.json', 'demo/renting.ms.json', 'demo/consumer.en.json', 'demo/consumer.ms.json', 'demo/police.en.json', 'demo/police.ms.json', 'demo/family.en.json', 'demo/family.ms.json', 'demo/housing.en.json', 'demo/housing.ms.json', 'demo/land.en.json', 'demo/land.ms.json', 'demo/scam.en.json', 'demo/scam.ms.json', 'demo/privacy.en.json', 'demo/privacy.ms.json', 'demo/harassment.en.json', 'demo/harassment.ms.json'];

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
  var net = fetch(e.request).then(function (r) {
    if (r.ok) { var copy = r.clone(); caches.open(CACHE).then(function (c) { c.put(e.request, copy); }); }
    return r;
  });
  var cached = function () { return caches.match(e.request); };
  var slow = new Promise(function (res) { setTimeout(function () { cached().then(function (hit) { if (hit) res(hit); }); }, 3000); });
  e.respondWith(Promise.race([net, slow]).catch(function () {
    return cached().then(function (hit) { return hit || Response.error(); });
  }));
});
