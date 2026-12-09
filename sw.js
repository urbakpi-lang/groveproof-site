/* EUDRzy — service worker per la pagina dei produttori (supply.html): si apre anche senza rete.
   Riguarda solo supply.html, i suoi file in /assets/ e le tessere della mappa già viste.
   Tutte le altre pagine e le chiamate al motore passano dalla rete come sempre. */
var V = "eudrzy-field-20261209b";
var CORE = ["/supply.html", "/assets/gp.js?v=20261209", "/assets/gp.css?v=20261209", "/assets/fonts/fonts.css", "/assets/geojson-tool.js",
  "/assets/iso-countries.json", "/assets/field.js?v=20261209", "/assets/field.css?v=20261209", "/assets/leaflet/leaflet.js", "/assets/leaflet/leaflet.css",
  "/assets/favicon.svg?v=2", "/assets/apple-touch-icon.png?v=2", "/assets/icon-192.png", "/assets/icon-512.png", "/supply.webmanifest"];
var TILES = "eudrzy-tiles", MAX_TILES = 600;

self.addEventListener("install", function (e) { e.waitUntil(caches.open(V).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener("activate", function (e) {
  e.waitUntil(caches.keys().then(function (ks) { return Promise.all(ks.filter(function (k) { return k !== V && k !== TILES; }).map(function (k) { return caches.delete(k); })); }).then(function () { return self.clients.claim(); }));
});
function trimTiles() { caches.open(TILES).then(function (c) { c.keys().then(function (ks) { if (ks.length > MAX_TILES) ks.slice(0, ks.length - MAX_TILES).forEach(function (k) { c.delete(k); }); }); }); }

self.addEventListener("fetch", function (e) {
  var r = e.request; if (r.method !== "GET") return;
  var u = new URL(r.url);
  if (u.hostname === "tiles.maps.eox.at" || u.hostname === "tile.openstreetmap.org") {
    e.respondWith(caches.open(TILES).then(function (c) { return c.match(r).then(function (hit) {
      return hit || fetch(r).then(function (res) { if (res.ok || res.type === "opaque") { c.put(r, res.clone()); trimTiles(); } return res; }); }); }));
    return;
  }
  if (u.origin !== location.origin) return;
  if (u.pathname === "/supply.html") {          // rete prima (testi aggiornati), copia salvata senza rete
    e.respondWith(fetch(r).then(function (res) { var cp = res.clone(); caches.open(V).then(function (c) { c.put("/supply.html", cp); }); return res; })
      .catch(function () { return caches.match("/supply.html"); }));
    return;
  }
  if (u.pathname.indexOf("/assets/") === 0 || u.pathname === "/supply.webmanifest") {
    e.respondWith(caches.match(r).then(function (hit) {
      var net = fetch(r).then(function (res) { if (res.ok) { var cp = res.clone(); caches.open(V).then(function (c) { c.put(r, cp); }); } return res; });
      return hit || net;
    }));
  }
});
