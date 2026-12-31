import assert from 'node:assert/strict';
import test from 'node:test';

import { ServiceWorker } from '../../../scripts/offline/serviceWorker.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';


const ORIGIN = 'https://zoo.example';
const MAP_URL = `${ORIGIN}/map.html`;
const FOCUS_MAP_URL = `${ORIGIN}/map.html?focus=African%20Lion`;
const VERSIONED_STYLE_URL = `${ORIGIN}/styles/styles.css?v=2`;
const CACHED_PAGE = '<html>cached</html>';
const STYLE_URL = `${ORIGIN}/styles/styles.css`;
const SW_URL = `${ORIGIN}/service-worker.js`;
const API_URL = `${ORIGIN}/api/get-map-data`;
const EXTERNAL_URL = 'https://cdn.example/lib.js';
const FAILED_TO_FETCH = 'Failed to fetch';
const CSS_BODY = 'body {}';


function _createCacheStorage(initialEntries = {}) {
   const stores = new Map();

   for (const [name, entries] of Object.entries(initialEntries)) {
      stores.set(name, new Map(Object.entries(entries)));
   }

   return {
      stores,
      async open(name) {
         if (!stores.has(name)) {
            stores.set(name, new Map());
         }
         const store = stores.get(name);
         return {
            async match(request) {
               const key = typeof request === 'string' ? request : request.url;
               return store.get(key);
            },
            async put(request, response) {
               const key = typeof request === 'string' ? request : request.url;
               store.set(key, response);
            },
         };
      },
      async keys() {
         return [...stores.keys()];
      },
      async delete(name) {
         return stores.delete(name);
      },
   };
}


function _createResponse(body, { ok = true, status = 200 } = {}) {
   return {
      ok,
      status,
      body,
      clone() {
         return _createResponse(body, { ok, status });
      },
   };
}


function _createWorkerScope({ fetchFn, cacheStorage }) {
   const listeners = new Map();
   let skippedWaiting = false;
   let claimedClients = false;

   const scope = {
      location: { origin: ORIGIN },
      caches: cacheStorage,
      fetch: fetchFn,
      skipWaiting() {
         skippedWaiting = true;
      },
      clients: {
         async claim() {
            claimedClients = true;
         },
      },
      addEventListener(type, handler) {
         listeners.set(type, handler);
      },
   };

   return {
      scope,
      listeners,
      wasSkippedWaiting: () => skippedWaiting,
      wasClaimedClients: () => claimedClients,
   };
}


test('Test_ShouldHandle_TestSameOriginGet_ExpectHandled', () => {
   assert.equal(ServiceWorker.shouldHandle({ method: 'GET', url: MAP_URL }, ORIGIN), true);
   assert.equal(ServiceWorker.shouldHandle({ method: 'GET', url: STYLE_URL }, ORIGIN), true);
});


test('Test_ShouldHandle_TestApiPostCrossOriginAndWorkerScript_ExpectIgnored', () => {
   assert.equal(ServiceWorker.shouldHandle({ method: 'POST', url: API_URL }, ORIGIN), false);
   assert.equal(ServiceWorker.shouldHandle({ method: 'GET', url: EXTERNAL_URL }, ORIGIN), false);
   assert.equal(ServiceWorker.shouldHandle({ method: 'GET', url: SW_URL }, ORIGIN), false);
});


test('Test_NetworkFirst_TestOnlineOkResponse_ExpectReturnsFreshAndCaches', async () => {
   const cacheStorage = _createCacheStorage();
   const fresh = _createResponse('<html>fresh</html>');
   const request = { method: 'GET', url: MAP_URL };

   const response = await ServiceWorker.networkFirst(request, {
      fetchFn: async () => fresh,
      cacheStorage,
   });

   assert.equal(response, fresh);
   assert.equal(cacheStorage.stores.get(ServiceWorker.CACHE_NAME).get(MAP_URL).body, '<html>fresh</html>');
});


test('Test_NetworkFirst_TestOnlineErrorStatus_ExpectReturnsWithoutCaching', async () => {
   const cacheStorage = _createCacheStorage();
   const notFound = _createResponse('missing', { ok: false, status: 404 });
   const request = { method: 'GET', url: MAP_URL };

   const response = await ServiceWorker.networkFirst(request, {
      fetchFn: async () => notFound,
      cacheStorage,
   });

   assert.equal(response, notFound);
   assert.equal(cacheStorage.stores.get(ServiceWorker.CACHE_NAME).has(MAP_URL), false);
});


test('Test_NetworkFirst_TestOfflineWithCachedPage_ExpectReturnsCachedResponse', async () => {
   const cached = _createResponse('<html>cached</html>');
   const cacheStorage = _createCacheStorage({
      [ServiceWorker.CACHE_NAME]: { [MAP_URL]: cached },
   });
   const request = { method: 'GET', url: MAP_URL };

   const response = await ServiceWorker.networkFirst(request, {
      fetchFn: async () => {
         throw new TypeError(FAILED_TO_FETCH);
      },
      cacheStorage,
   });

   assert.equal(response, cached);
});


test('Test_NetworkFirst_TestOfflineWithoutCache_ExpectRejects', async () => {
   const cacheStorage = _createCacheStorage();
   const request = { method: 'GET', url: MAP_URL };

   await assert.rejects(() => ServiceWorker.networkFirst(request, {
      fetchFn: async () => {
         throw new TypeError(FAILED_TO_FETCH);
      },
      cacheStorage,
   }));
});


test('Test_CleanOldCaches_TestOldAndCurrent_ExpectDeletesOnlyOld', async () => {
   const cacheStorage = _createCacheStorage({
      'tzg-static-v0': { [MAP_URL]: _createResponse('old') },
      [ServiceWorker.CACHE_NAME]: { [MAP_URL]: _createResponse('current') },
   });

   await ServiceWorker.cleanOldCaches(cacheStorage);

   assert.deepEqual([...cacheStorage.stores.keys()], [ServiceWorker.CACHE_NAME]);
});


test('Test_WarmCache_TestMixedUrls_ExpectCachesOnlyMissingSameOriginOk', async () => {
   const existing = _createResponse('existing');
   const cacheStorage = _createCacheStorage({
      [ServiceWorker.CACHE_NAME]: { [MAP_URL]: existing },
   });
   const fetched = [];

   await ServiceWorker.warmCache([MAP_URL, STYLE_URL, EXTERNAL_URL, SW_URL, `${ORIGIN}/missing.js`], {
      fetchFn: async (url) => {
         fetched.push(url);
         if (url === STYLE_URL) {
            return _createResponse(CSS_BODY);
         }
         throw new TypeError('network down');
      },
      cacheStorage,
      origin: ORIGIN,
   });

   assert.deepEqual(fetched, [STYLE_URL, `${ORIGIN}/missing.js`]);
   assert.equal(cacheStorage.stores.get(ServiceWorker.CACHE_NAME).get(MAP_URL), existing);
   assert.equal(cacheStorage.stores.get(ServiceWorker.CACHE_NAME).get(STYLE_URL).body, CSS_BODY);
});


test('Test_Bind_TestLifecycleFetchAndMessage_ExpectHandlesAllWorkerEvents', async () => {
   const cached = _createResponse('<html>cached</html>');
   const cacheStorage = _createCacheStorage({
      'tzg-old': {},
      [ServiceWorker.CACHE_NAME]: { [MAP_URL]: cached },
   });
   const worker = _createWorkerScope({
      fetchFn: async (req) => {
         const url = typeof req === 'string' ? req : req.url;
         if (url === STYLE_URL) {
            return _createResponse('css');
         }
         throw new TypeError('offline');
      },
      cacheStorage,
   });

   ServiceWorker.bindIfWorker({});
   ServiceWorker.bindIfWorker(worker.scope);

   worker.listeners.get('install')();
   assert.equal(worker.wasSkippedWaiting(), true);

   let activatePromise = null;
   worker.listeners.get('activate')({
      waitUntil(promise) {
         activatePromise = promise;
      },
   });
   await activatePromise;
   assert.equal(worker.wasClaimedClients(), true);
   assert.deepEqual([...cacheStorage.stores.keys()], [ServiceWorker.CACHE_NAME]);

   let respondedPromise = null;
   worker.listeners.get('fetch')({
      request: { method: 'GET', url: MAP_URL },
      respondWith(promise) {
         respondedPromise = promise;
      },
   });
   assert.equal(await respondedPromise, cached);

   let postHandled = false;
   worker.listeners.get('fetch')({
      request: { method: 'POST', url: API_URL },
      respondWith() {
         postHandled = true;
      },
   });
   assert.equal(postHandled, false);

   let messagePromise = null;
   worker.listeners.get('message')({
      data: { type: ServiceWorker.WARM_CACHE_MESSAGE, urls: [STYLE_URL] },
      waitUntil(promise) {
         messagePromise = promise;
      },
   });
   await messagePromise;
   assert.equal(cacheStorage.stores.get(ServiceWorker.CACHE_NAME).get(STYLE_URL).body, 'css');

   let otherMessageHandled = false;
   worker.listeners.get('message')({
      data: { type: 'other' },
      waitUntil() {
         otherMessageHandled = true;
      },
   });
   assert.equal(otherMessageHandled, false);
});


test('Test_NetworkFirst_TestOfflinePageWithQuery_ExpectCachedPage', async () => {
   const cached = _createResponse(CACHED_PAGE);
   const cacheStorage = _createCacheStorage({
      [ServiceWorker.CACHE_NAME]: { [MAP_URL]: cached, [STYLE_URL]: _createResponse(CSS_BODY) },
   });
   const worker = _createWorkerScope({
      fetchFn: async () => {
         throw new TypeError(FAILED_TO_FETCH);
      },
      cacheStorage,
   });
   ServiceWorker.bind(worker.scope);

   let responded = null;
   worker.listeners.get('fetch')({
      request: { method: 'GET', mode: 'navigate', url: FOCUS_MAP_URL },
      respondWith(promise) {
         responded = promise;
      },
   });
   assert.equal(await responded, cached);

   let assetResponse = null;
   worker.listeners.get('fetch')({
      request: { method: 'GET', url: VERSIONED_STYLE_URL },
      respondWith(promise) {
         assetResponse = promise;
      },
   });
   await assert.rejects(assetResponse);
});


test('Test_NetworkFirst_TestOnlinePagesWithDifferentQueries_ExpectSingleCachedPage', async () => {
   const cacheStorage = _createCacheStorage();

   for (const url of [MAP_URL, FOCUS_MAP_URL, VERSIONED_STYLE_URL]) {
      await ServiceWorker.networkFirst({ method: 'GET', mode: 'navigate', url }, {
         fetchFn: async () => _createResponse(CACHED_PAGE),
         cacheStorage,
      });
   }

   assert.deepEqual([...cacheStorage.stores.get(ServiceWorker.CACHE_NAME).keys()], [MAP_URL, VERSIONED_STYLE_URL]);
});


test('Test_WarmCache_TestFirstVisitWithQuery_ExpectPageCachedWithoutQuery', async () => {
   const cacheStorage = _createCacheStorage();

   await ServiceWorker.warmCache([FOCUS_MAP_URL, MAP_URL], {
      fetchFn: async () => _createResponse(CACHED_PAGE),
      cacheStorage,
      origin: ORIGIN,
   });

   assert.deepEqual([...cacheStorage.stores.get(ServiceWorker.CACHE_NAME).keys()], [MAP_URL]);
});
