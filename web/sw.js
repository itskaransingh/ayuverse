// Saathi service worker: offline shell + push notifications for dose reminders.
const SHELL = "ayuverse-v1", FILES = ["/patient.html", "/assets/app.css", "/assets/app.js", "/assets/icon.svg", "/manifest.webmanifest"];
self.addEventListener("install", e => e.waitUntil(caches.open(SHELL).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).pathname.startsWith("/api/")) return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});
self.addEventListener("push", e => {
  const d = e.data ? e.data.json() : {title: "Saathi", body: "You have a new update from your Vaidya."};
  e.waitUntil(self.registration.showNotification(d.title || "Saathi", {body: d.body, icon: "/assets/icon.svg", data: d.url || "/patient.html"}));
});
self.addEventListener("notificationclick", e => { e.notification.close(); e.waitUntil(clients.openWindow(e.notification.data)); });
