/* ============================================================================
 * Is It Legal? India — Offline-First PWA Service Worker (docs/sw.js)
 *
 * Pre-caches the entire app shell, 120 curated citizen traps, 45 repealed laws,
 * 37 jurisdictions, global cross-India index, and the Constitution of India
 * (129 KB) on first visit. Permanently caches every visited State, Central,
 * and Regulator shard for offline street-level access.
 * ============================================================================ */

"use strict";

const CACHE_SHELL = "lil-shell-v6";
const CACHE_SHARDS = "lil-shards-v6";
const CACHE_FONTS = "lil-fonts-v6";
const ACTIVE_CACHES = new Set([CACHE_SHELL, CACHE_SHARDS, CACHE_FONTS]);

const SHELL_ASSETS = [
  "./",
  "./index.html",
  "./assets/styles.css",
  "./assets/upi-rti.js",
  "./assets/context-advisor.js",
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
        const resp = await fetch(new Request(resolved, { credentials: "same-origin", cache: "reload" }));
        if (resp && resp.status === 200) {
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

async function cacheFirstAsset(cacheName, request) {
  const cache = await caches.open(cacheName);
  const cached = await cache.match(request);
  if (cached) return cached;

  try {
    const resp = await fetch(request);
    if (resp && resp.status === 200) {
      cache.put(request, resp.clone()).catch(() => {});
    }
    return resp;
  } catch (_) {
    return new Response("", { status: 503 });
  }
}

async function networkFirstHtml(request, url) {
  const cache = await caches.open(CACHE_SHELL);
  try {
    const resp = await fetch(request);
    if (resp && resp.status === 200) {
      cache.put(request, resp.clone()).catch(() => {});
    }
    return resp;
  } catch (_) {
    const fallback =
      (await cache.match(request)) ||
      (url && url.search ? await cache.match(url.origin + url.pathname) : null) ||
      (await cache.match(resolveSwUrl("./index.html"))) ||
      (await cache.match(resolveSwUrl("./")));
    if (fallback) return fallback;
    return new Response("Offline — please reconnect once to load Is It Legal? India.", {
      status: 503,
      headers: { "Content-Type": "text/plain; charset=utf-8" }
    });
  }
}

async function networkFirstShell(request, url, isJson) {
  const cache = await caches.open(CACHE_SHELL);
  try {
    const resp = await fetch(request);
    if (resp && resp.status === 200) {
      cache.put(request, resp.clone()).catch(() => {});
    }
    return resp;
  } catch (_) {
    const cached =
      (await cache.match(request)) ||
      (url && url.search ? await cache.match(url.origin + url.pathname) : null);
    if (cached) return cached;
    if (isJson) {
      return new Response(JSON.stringify({ error: "offline" }), {
        status: 503,
        headers: { "Content-Type": "application/json; charset=utf-8" }
      });
    }
    return new Response("", { status: 503 });
  }
}

async function staleWhileRevalidateFont(request, offlineFallback) {
  const cache = await caches.open(CACHE_FONTS);
  const cached = await cache.match(request);

  const networkPromise = fetch(request)
    .then((resp) => {
      if (resp && (resp.ok || resp.type === "opaque")) {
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

  return offlineFallback();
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
      staleWhileRevalidateFont(
        request,
        () => new Response("", {
          status: 200,
          headers: { "Content-Type": isStylesheet ? "text/css; charset=utf-8" : "application/octet-stream" }
        })
      )
    );
    return;
  }

  // 2) Never intercept other cross-origin requests (e.g. HuggingFace / ONNX / CDNs)
  if (url.origin !== self.location.origin) return;

  const path = url.pathname;

  // 3) Immutable large .json.gz shards & global index: Cache-First (stored offline)
  if (path.endsWith(".json.gz") && path.includes("/data/shards/")) {
    event.respondWith(cacheFirstAsset(CACHE_SHARDS, request));
    return;
  }
  if (path.endsWith("global-index.json.gz")) {
    event.respondWith(cacheFirstAsset(CACHE_SHELL, request));
    return;
  }

  // 4) Static images & SVGs: Cache-First
  if (path.endsWith(".svg") || path.endsWith(".png")) {
    event.respondWith(cacheFirstAsset(CACHE_SHELL, request));
    return;
  }

  // 5) Same-origin HTML navigations / documents: Network-First (no ignoreSearch)
  const accept = request.headers ? (request.headers.get("accept") || "") : "";
  if (
    request.mode === "navigate" ||
    path.endsWith("/") ||
    path.endsWith(".html") ||
    accept.includes("text/html")
  ) {
    event.respondWith(networkFirstHtml(request, url));
    return;
  }

  // 6) Same-origin JS, CSS, JSON, webmanifest: Network-First (no ignoreSearch)
  if (path.endsWith(".json") || path.endsWith(".webmanifest")) {
    event.respondWith(networkFirstShell(request, url, true));
    return;
  }
  if (path.endsWith(".js") || path.endsWith(".css")) {
    event.respondWith(networkFirstShell(request, url, false));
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
