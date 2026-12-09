/* ============================================================================
 * Is It Legal? India — Offline-First PWA Service Worker (docs/sw.js)
 *
 * Pre-caches the entire app shell, 110 curated citizen traps, 45 repealed laws,
 * 37 jurisdictions, global cross-India index, and the Constitution of India
 * (129 KB) on first visit. Permanently caches every visited State, Central,
 * and Regulator shard for offline street-level access.
 * ============================================================================ */

"use strict";

const CACHE_SHELL = "lil-shell-v4";
const CACHE_SHARDS = "lil-shards-v4";
const CACHE_FONTS = "lil-fonts-v4";
const ACTIVE_CACHES = new Set([CACHE_SHELL, CACHE_SHARDS, CACHE_FONTS]);

const SHELL_ASSETS = [
  "./",
  "./index.html",
  "./assets/styles.css",
  "./assets/upi-rti.js",
  "./assets/local-ai.js",
  "./assets/app.js",
  "./assets/search-worker.js",
  "./assets/ai-worker.js",
  "./assets/favicon.svg",
  "./assets/lean-logo.svg",
  "./assets/lean-logo-white.svg",
  "./manifest.webmanifest",
  "./data/rules.json",
  "./data/repealed.json",
  "./data/jurisdictions.json",
  "./data/manifest.json",
  "./data/global-index.json.gz"
];

const INITIAL_SHARDS = [
  "./data/shards/constitution.json.gz"
];

const FONT_ORIGINS = new Set([
  "https://fonts.googleapis.com",
  "https://fonts.gstatic.com"
]);

function resolveSwUrl(relUrl) {
  if (self.location && self.location.href) {
    try {
      return new URL(relUrl, self.location.href).href;
    } catch (_) {
      return relUrl;
    }
  }
  return relUrl;
}

async function precacheUrls(cacheName, urls) {
  const cache = await caches.open(cacheName);
  await Promise.all(
    urls.map(async (url) => {
      try {
        const resolved = resolveSwUrl(url);
        const resp = await fetch(new Request(resolved, { credentials: "same-origin" }));
        if (resp && resp.ok) {
          await cache.put(resolved, resp);
        }
      } catch (_) {
        // Resilient precaching: never abort SW installation over one transient failure
      }
    })
  );
}

self.addEventListener("install", (event) => {
  event.waitUntil(
    Promise.all([
      precacheUrls(CACHE_SHELL, SHELL_ASSETS),
      precacheUrls(CACHE_SHARDS, INITIAL_SHARDS)
    ]).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys
          .filter((key) => key.startsWith("lil-") && !ACTIVE_CACHES.has(key))
          .map((key) => caches.delete(key))
      )
    ).then(() => self.clients.claim())
  );
});

async function matchShell(cache, request) {
  const exact = await cache.match(request);
  if (exact) return exact;
  return cache.match(request, { ignoreSearch: true });
}

async function cacheFirstShard(request) {
  const cache = await caches.open(CACHE_SHARDS);
  const cached = (await cache.match(request)) || (await cache.match(request, { ignoreSearch: true }));
  if (cached) return cached;

  const resp = await fetch(request);
  if (resp && resp.ok) {
    cache.put(request, resp.clone()).catch(() => {});
  }
  return resp;
}

async function networkFirstHtml(request) {
  const cache = await caches.open(CACHE_SHELL);
  try {
    const resp = await fetch(request);
    if (resp && resp.ok) {
      cache.put(request, resp.clone()).catch(() => {});
    }
    return resp;
  } catch (_) {
    const fallback =
      (await matchShell(cache, request)) ||
      (await cache.match(resolveSwUrl("./index.html"))) ||
      (await cache.match(resolveSwUrl("./")));
    if (fallback) return fallback;
    return new Response("Offline — please reconnect once to load Is It Legal? India.", {
      status: 503,
      headers: { "Content-Type": "text/plain; charset=utf-8" }
    });
  }
}

async function networkFirstData(request) {
  const cache = await caches.open(CACHE_SHELL);
  try {
    const resp = await fetch(request);
    if (resp && resp.ok) {
      cache.put(request, resp.clone()).catch(() => {});
    }
    return resp;
  } catch (_) {
    const cached = await matchShell(cache, request);
    if (cached) return cached;
    return new Response(JSON.stringify({ error: "offline" }), {
      status: 503,
      headers: { "Content-Type": "application/json; charset=utf-8" }
    });
  }
}

async function staleWhileRevalidate(cacheName, request, allowOpaque, offlineFallback) {
  const cache = await caches.open(cacheName);
  const cached = (await cache.match(request)) || (await cache.match(request, { ignoreSearch: true }));

  const networkPromise = fetch(request)
    .then((resp) => {
      if (resp && (resp.ok || (allowOpaque && resp.type === "opaque"))) {
        cache.put(request, resp.clone()).catch(() => {});
      }
      return resp;
    })
    .catch(() => null);

  if (cached) {
    return cached;
  }

  const netResp = await networkPromise;
  if (netResp) return netResp;

  if (offlineFallback) return offlineFallback();
  return new Response("", { status: 504 });
}

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (!request || request.method !== "GET") return;

  let url;
  try {
    url = new URL(request.url);
  } catch (_) {
    return;
  }

  if (url.protocol !== "http:" && url.protocol !== "https:") return;

  // 1) Google Fonts: Stale-While-Revalidate (never fails offline)
  if (FONT_ORIGINS.has(url.origin)) {
    const isStylesheet = url.origin === "https://fonts.googleapis.com";
    event.respondWith(
      staleWhileRevalidate(
        CACHE_FONTS,
        request,
        true,
        () => new Response("", {
          status: 200,
          headers: { "Content-Type": isStylesheet ? "text/css; charset=utf-8" : "application/octet-stream" }
        })
      )
    );
    return;
  }

  // 2) Never intercept other cross-origin requests unexpectedly
  if (url.origin !== self.location.origin) return;

  const path = url.pathname;

  // 3) Same-origin .json.gz law shards: Cache-First (stored permanently offline)
  if (path.endsWith(".json.gz") && path.includes("/data/shards/")) {
    event.respondWith(cacheFirstShard(request));
    return;
  }

  // 4) Same-origin HTML navigations / documents: Network-First with offline fallback
  const accept = request.headers ? (request.headers.get("accept") || "") : "";
  if (
    request.mode === "navigate" ||
    path.endsWith("/") ||
    path.endsWith(".html") ||
    accept.includes("text/html")
  ) {
    event.respondWith(networkFirstHtml(request));
    return;
  }

  // 5) Same-origin JSON data & global index: Network-First with fast cache fallback
  if (path.endsWith(".json") || path.endsWith("global-index.json.gz")) {
    event.respondWith(networkFirstData(request));
    return;
  }

  // 6) Same-origin static assets (CSS, JS, SVG, PNG, webmanifest): Stale-While-Revalidate
  if (
    path.endsWith(".css") ||
    path.endsWith(".js") ||
    path.endsWith(".svg") ||
    path.endsWith(".png") ||
    path.endsWith(".webmanifest")
  ) {
    event.respondWith(staleWhileRevalidate(CACHE_SHELL, request, false));
  }
});

self.addEventListener("message", (event) => {
  const data = event && event.data;
  if (!data || typeof data !== "object") return;

  if (data.type === "SKIP_WAITING") {
    self.skipWaiting();
    return;
  }

  if (data.type === "CLEAR_SHARD_CACHE") {
    event.waitUntil(
      caches.delete(CACHE_SHARDS).then(() => {
        if (event.ports && event.ports[0]) {
          event.ports[0].postMessage({ type: "SHARD_CACHE_CLEARED", ok: true });
        }
      })
    );
    return;
  }

  if (data.type === "GET_SW_STATUS") {
    event.waitUntil(
      Promise.all([
        caches.open(CACHE_SHELL).then((c) => c.keys()),
        caches.open(CACHE_SHARDS).then((c) => c.keys())
      ]).then(([shellKeys, shardKeys]) => {
        if (event.ports && event.ports[0]) {
          event.ports[0].postMessage({
            type: "SW_STATUS",
            shellCount: shellKeys.length,
            shardCount: shardKeys.length,
            shardUrls: shardKeys.map((r) => r.url)
          });
        }
      })
    );
  }
});
