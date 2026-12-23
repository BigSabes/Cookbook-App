
const CACHE_NAME = 'recipe-edit-shell-v6-auth';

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
      .then(cache => cache.addAll(
        SHELL.map(path => new Request(
          new URL(path, self.registration.scope),
          { cache: 'reload' }
        ))
      ))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys.filter(k =>
          k.startsWith('recipe-edit-shell-') &&
          k !== CACHE_NAME
        ).map(k => caches.delete(k))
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
    [
      scope.pathname,
      new URL('./index.html', scope).pathname
    ].includes(url.pathname)
  ) {
    const authCallback = [
      'auth',
      'code',
      'token_hash',
      'error',
      'error_code',
      'access_token',
      'refresh_token',
      'type'
    ].some(k => url.searchParams.has(k));

    event.respondWith((async () => {
      try {
        const response = await fetch(req, {
          cache: 'no-store'
        });

        if (
          response.ok &&
          !authCallback &&
          !url.search
        ) {
          await (await caches.open(CACHE_NAME))
            .put(
              new URL('./index.html', scope),
              response.clone()
            );
        }

        return response;

      } catch {
        if (authCallback) {
          return new Response(
            '<!doctype html><meta name="viewport" content="width=device-width"><title>Nonna’s Notes</title><body style="font:16px system-ui;padding:28px;background:#f6f1e8;color:#35382d"><h1>Reconnect to continue</h1><p>Open your email link again when you have an internet connection.</p></body>',
            {
              status: 503,
              headers: {
                'Content-Type': 'text/html;charset=utf-8',
                'Cache-Control': 'no-store'
              }
            }
          );
        }

        return (
          await caches.match(
            new URL('./index.html', scope)
          )
        ) || Response.error();
      }
    })());

  } else if (
    shellPaths.includes(url.pathname) &&
    !url.search
  ) {
    event.respondWith((async () =>
      (await caches.match(req)) || fetch(req)
    )());
  }
});
