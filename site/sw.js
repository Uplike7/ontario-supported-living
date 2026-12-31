/* Ontario Supported Living — minimal preview service worker.
   Caches the public guides shell for offline reading. Public pages only:
   the script is registered solely on pages built with door="public". */
const CACHE = "osl-public-v24";
const CORE = [
  "./",
  "index.html",
  "families.html",
  "guidance.html",
  "aging.html",
  "navigator.html",
  "guide-aging-home.html",
  "guide-respite-seniors.html",
  "guide-home-safety.html",
  "guide-caregiver-90-days.html",
  "guide-leaving-hospital.html",
  "guide-retirement-vs-ltc.html",
  "guide-power-of-attorney.html",
  "guide-driving-after-80.html",
  "region-toronto.html",
  "region-ottawa.html",
  "region-hamilton-niagara.html",
  "region-waterloo-wellington.html",
  "region-london-middlesex.html",
  "region-york-durham-peel.html",
  "region-northern-ontario.html",
  "region-thunder-bay-northwest.html",
  "region-eastern-ontario.html",
  "region-windsor-essex.html",
  "region-halton.html",
  "region-simcoe-muskoka.html",
  "region-peterborough-kawarthas.html",
  "checklists.html",
  "privacy.html",
  "terms.html",
  "help.html",
  "fr-aging.html",
  "fr-help.html",
  "fr-navigator.html",
  "fr-region-ottawa.html",
  "directory.html",
  "jobs.html",
  "housing-finder.html",
  "referrals.html",
  "join.html",
  "style.css",
  "manifest.webmanifest"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => cache.addAll(CORE)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || url.pathname.startsWith("/api/") || /^\/room(\.html)?\/?$/.test(url.pathname)) return;
  // Cache-first for guide pages so they read offline; network falls back to cache elsewhere.
  event.respondWith(
    caches.match(req).then((hit) => {
      const network = fetch(req).then((res) => {
        if (res && res.ok) {
          const copy = res.clone();
          caches.open(CACHE).then((cache) => cache.put(req, copy));
        }
        return res;
      }).catch(() => hit);
      return hit || network;
    })
  );
});
