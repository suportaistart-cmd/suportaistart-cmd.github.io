/* Service worker: pagina pornește instant și merge fără semnal. Datele comune (alt domeniu) nu se pun în cache aici. */
const V = "mla-v3";
const CORE = ["./", "index.html", "config.js", "qr.js", "icon.svg", "icon-192.png", "icon-512.png", "manifest.webmanifest", "data.json", "fonts/instrument-sans-latin.woff2", "fonts/bricolage-grotesque-latin.woff2"];
self.addEventListener("install", e => { e.waitUntil(caches.open(V).then(c => c.addAll(CORE.map(u => new Request(u, {cache: "reload"})))).catch(() => {})); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url);
  const same = u.origin === location.origin, font = /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  if (!same && !font) return;
  const fresh = same && (r.mode === "navigate" || /\.(html|js|json)$/.test(u.pathname) || u.pathname.endsWith("/"));
  if (fresh) {
    e.respondWith(fetch(r).then(res => { if (res.ok) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })
      .catch(() => caches.match(r).then(m => m || caches.match("index.html"))));
  } else {
    e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => { if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })));
  }
});

/* Notificări: click deschide aplicația pe anunțul potrivit */
self.addEventListener("notificationclick", e => {
  e.notification.close(); const hash = (e.notification.data && e.notification.data.hash) || "";
  e.waitUntil(self.clients.matchAll({type: "window", includeUncontrolled: true}).then(cs => {
    for (const c of cs) { if ("focus" in c) { c.navigate ? c.navigate("./#" + hash).catch(() => {}) : 0; return c.focus(); } }
    return self.clients.openWindow("./#" + hash);
  }));
});
/* Verificare periodică cu aplicația închisă (aplicație instalată, Chrome/Edge): actualizează numărul de pe iconiță */
async function checkNew() {
  const c = await caches.open("mla-prefs"); const r = await c.match("prefs"); if (!r) return;
  const p = await r.json(); if (!p.on || !p.store) return;
  let d; try { d = await (await fetch(p.store, {cache: "no-store"})).json(); if (Array.isArray(d)) d = (d[0] || {}).doc || {}; } catch { return; }
  const since = p.seen || 0, mine = new Set(p.mine || []);
  const jobs = (d.anunturi || []).filter(a => (a.creatLa || 0) > since && a.autorId !== p.uid && a.status !== "atribuit" &&
    (p.specs || []).some(s => (s.cats || []).includes(a.categorie) && (!(s.orase || []).length || s.orase.includes(a.oras))));
  const offers = (d.oferte || []).filter(o => (o.creatLa || 0) > since && mine.has(o.anuntId) && o.autorId !== p.uid);
  /* Fără mesaje: doar numărul de pe iconiță (lucrări potrivite + oferte noi de la ultima deschidere) */
  p.unseen = (p.unseen || 0) + jobs.length + offers.length;
  if (p.unseen && "setAppBadge" in self.navigator) { try { await self.navigator.setAppBadge(p.unseen); } catch {} }
  p.seen = Date.now(); await c.put("prefs", new Response(JSON.stringify(p), {headers: {"Content-Type": "application/json"}}));
}
self.addEventListener("periodicsync", e => { if (e.tag === "lucrari-noi") e.waitUntil(checkNew()); });
