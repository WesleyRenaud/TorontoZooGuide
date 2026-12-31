export class ServiceWorker {
   static CACHE_NAME = 'tzg-static-v1';
   static SCRIPT_PATH = '/service-worker.js';
   static WARM_CACHE_MESSAGE = 'tzg-warm-cache';
   static GET_METHOD = 'GET';
   static PAGE_EXTENSION = '.html';

   static isCacheableUrl(urlString, origin) {
      const url = new URL(urlString);

      return url.origin === origin && url.pathname !== ServiceWorker.SCRIPT_PATH;
   }

   static shouldHandle(request, origin) {
      return request.method === ServiceWorker.GET_METHOD
         && ServiceWorker.isCacheableUrl(request.url, origin);
   }

   static cacheKey(urlString) {
      const url = new URL(urlString);

      if (url.pathname.endsWith(ServiceWorker.PAGE_EXTENSION)) {
         url.search = '';
         url.hash = '';
      }

      return url.href;
   }

   static async cleanOldCaches(cacheStorage = caches) {
      const names = await cacheStorage.keys();

      await Promise.all(
         names
            .filter(name => name !== ServiceWorker.CACHE_NAME)
            .map(name => cacheStorage.delete(name)),
      );
   }

   static async networkFirst(request, { fetchFn = fetch, cacheStorage = caches } = {}) {
      const cache = await cacheStorage.open(ServiceWorker.CACHE_NAME);
      const key = ServiceWorker.cacheKey(request.url);

      try {
         const response = await fetchFn(request.url, { cache: 'no-cache' });

         if (response.ok) {
            await cache.put(key, response.clone());
         }

         return response;
      }
      catch (error) {
         const cached = await cache.match(key);

         if (cached) {
            return cached;
         }

         throw error;
      }
   }

   static async warmCache(urls, { fetchFn = fetch, cacheStorage = caches, origin = self.location.origin } = {}) {
      const cache = await cacheStorage.open(ServiceWorker.CACHE_NAME);
      const cacheableUrls = new Set(
         urls
            .filter(url => ServiceWorker.isCacheableUrl(url, origin))
            .map(url => ServiceWorker.cacheKey(url)),
      );

      await Promise.all([...cacheableUrls].map(async (url) => {
         if (await cache.match(url)) {
            return;
         }

         const response = await fetchFn(url).catch(() => null);

         if (response && response.ok) {
            await cache.put(url, response.clone());
         }
      }));
   }

   static bind(scope) {
      scope.addEventListener('install', () => {
         scope.skipWaiting();
      });

      scope.addEventListener('activate', (event) => {
         event.waitUntil(
            ServiceWorker.cleanOldCaches(scope.caches).then(() => scope.clients.claim()),
         );
      });

      scope.addEventListener('fetch', (event) => {
         if (!ServiceWorker.shouldHandle(event.request, scope.location.origin)) {
            return;
         }

         event.respondWith(
            ServiceWorker.networkFirst(event.request, {
               fetchFn: scope.fetch.bind(scope),
               cacheStorage: scope.caches,
            }),
         );
      });

      scope.addEventListener('message', (event) => {
         if (event.data && event.data.type === ServiceWorker.WARM_CACHE_MESSAGE) {
            event.waitUntil(
               ServiceWorker.warmCache(event.data.urls, {
                  fetchFn: scope.fetch.bind(scope),
                  cacheStorage: scope.caches,
                  origin: scope.location.origin,
               }),
            );
         }
      });
   }

   static bindIfWorker(scope = globalThis) {
      if (typeof scope.skipWaiting === 'function') {
         ServiceWorker.bind(scope);
      }
   }

   static {
      ServiceWorker.bindIfWorker();
   }
}
