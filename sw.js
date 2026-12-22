
const CACHE_NAME = 'recipe-edit-shell-v4';

const SHELL = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(cache => cache.addAll(SHELL))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys
          .filter(k =>
            k.startsWith('recipe-edit-shell-') &&
            k !== CACHE_NAME
          )
          .map(k => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  const url = new URL(req.url);

  if (
    req.method !== 'GET' ||
    url.origin !== self.location.origin
  ) return;

  const scope = new URL(self.registration.scope);

  const shellPaths = SHELL.map(
    p => new URL(p, scope).pathname
  );

  if (
    req.mode === 'navigate' &&
    shellPaths.includes(url.pathname)
  ) {
    event.respondWith((async () => {
      try {
        const response = await fetch(req);

        if (response.ok) {
          await (await caches.open(CACHE_NAME)).put(
            new URL('./index.html', scope),
            response.clone()
          );
        }

        return response;
      } catch {
        return (
          await caches.match(
            new URL('./index.html', scope)
          )
        ) || Response.error();
      }
    })());

  } else if (shellPaths.includes(url.pathname)) {
    event.respondWith((async () => {
      const cached = await caches.match(req);

      if (cached) return cached;

      return fetch(req);
    })());
  }
});
