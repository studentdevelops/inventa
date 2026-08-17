/* ARCHITECTURE NOTE
 *  Service worker for the Inventa PWA.
 *
 *  Strategy:
 *  - Versioned cache name. A version bump atomically invalidates the
 *    previous app shell: the new worker activates, clears the old
 *    cache, and claims open clients. The browser coordinates the swap
 *    with the app via the `message` postMessage protocol in
 *    lib/pwa/status.ts.
 *  - Navigation requests fall back to the cached app shell (network
 *    first for non-GET; stale-while-revalidate for the shell).
 *  - No POST/PUT/DELETE requests are ever cached. Offline mutations
 *    flow through the IndexedDB application queue (lib/offline), not
 *    through the network cache. Background Sync is used opportunistically
 *    and degrades to the in-app queue automatically.
 */

const CACHE_VERSION = "v1";
const SHELL_CACHE = `inventa-shell-${CACHE_VERSION}`;
const STATIC_CACHE = `inventa-static-${CACHE_VERSION}`;

const SHELL_URLS = ["/", "/login", "/manifest.webmanifest"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches
      .open(SHELL_CACHE)
      .then((cache) => cache.addAll(SHELL_URLS))
      .then(() => self.skipWaiting()),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((key) => key.startsWith("inventa-") && key !== SHELL_CACHE && key !== STATIC_CACHE)
            .map((key) => caches.delete(key)),
        ),
      )
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  const { request } = event;

  if (request.method !== "GET") {
    return;
  }

  const url = new URL(request.url);

  if (url.origin !== self.location.origin) {
    return;
  }

  if (url.pathname.startsWith("/api/")) {
    event.respondWith(
      fetch(request).catch(() => new Response(JSON.stringify({ error: { code: "OFFLINE", message: "Network unavailable" } }), {
        status: 503,
        headers: { "Content-Type": "application/json" },
      })),
    );
    return;
  }

  const isStaticAsset = url.pathname.startsWith("/_next/static/") || url.pathname.startsWith("/fonts/");

  if (isStaticAsset) {
    event.respondWith(staleWhileRevalidate(request, STATIC_CACHE));
    return;
  }

  if (request.mode === "navigate") {
    event.respondWith(networkFirstShell(request));
  }
});

async function staleWhileRevalidate(request, cacheName) {
  const cache = await caches.open(cacheName);
  const cached = await cache.match(request);
  const network = fetch(request)
    .then((response) => {
      if (response.ok) {
        cache.put(request, response.clone());
      }
      return response;
    })
    .catch(() => cached);

  return cached || network;
}

async function networkFirstShell(request) {
  try {
    const response = await fetch(request);
    const cache = await caches.open(SHELL_CACHE);
    cache.put("/", response.clone());
    return response;
  } catch {
    const cache = await caches.open(SHELL_CACHE);
    const fallback = (await cache.match(request)) || (await cache.match("/"));
    if (fallback) {
      return fallback;
    }
    return new Response("Offline", { status: 503, headers: { "Content-Type": "text/plain" } });
  }
}

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") {
    self.skipWaiting();
  }
});

self.addEventListener("sync", (event) => {
  if (event.tag === "inventa-sync") {
    event.waitUntil(
      self.clients.matchAll().then((clients) => {
        for (const client of clients) {
          client.postMessage({ type: "SYNC_TRIGGERED" });
        }
      }),
    );
  }
});