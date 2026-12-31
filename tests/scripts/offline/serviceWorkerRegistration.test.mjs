import assert from 'node:assert/strict';
import test from 'node:test';

import { ServiceWorker } from '../../../scripts/offline/serviceWorker.js';
import { ServiceWorkerRegistration } from '../../../scripts/offline/serviceWorkerRegistration.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';


const ORIGIN = 'https://zoo.example';
const MAP_URL = `${ORIGIN}/map.html`;
const STYLE_URL = `${ORIGIN}/styles/styles.css`;
const SW_URL = `${ORIGIN}/service-worker.js`;
const EXTERNAL_URL = 'https://cdn.example/lib.js';


test('Test_Register_TestUncontrolledPage_ExpectRegistersAndWarmsPageUrls', async () => {
   const originalNavigator = globalThis.navigator;
   const originalWindow = globalThis.window;
   const originalPerformance = globalThis.performance;
   const registered = [];
   const posted = [];
   const ready = Promise.resolve({
      active: {
         postMessage(message) {
            posted.push(message);
         },
      },
   });

   Object.defineProperty(globalThis, 'navigator', {
      configurable: true,
      value: {
         serviceWorker: {
            controller: null,
            register: async (path, options) => {
               registered.push({ path, options });
               return {};
            },
            ready,
         },
      },
   });
   globalThis.window = { location: { origin: ORIGIN, href: MAP_URL } };
   const originalDocument = globalThis.document;
   globalThis.document = {
      readyState: 'complete',
      querySelectorAll: () => [
         { href: STYLE_URL },
         { src: EXTERNAL_URL },
      ],
   };
   globalThis.performance = {
      getEntriesByType: () => [
         { name: STYLE_URL },
         { name: EXTERNAL_URL },
         { name: SW_URL },
      ],
   };

   using cleanup = deferCleanup(() => {
      Object.defineProperty(globalThis, 'navigator', {
         configurable: true,
         value: originalNavigator,
      });
      globalThis.window = originalWindow;
      globalThis.document = originalDocument;
      globalThis.performance = originalPerformance;
   });

   ServiceWorkerRegistration.register();
   await ready;

   assert.deepEqual(registered, [{ path: ServiceWorker.SCRIPT_PATH, options: { type: 'module' } }]);
   assert.deepEqual(posted, [{
      type: ServiceWorker.WARM_CACHE_MESSAGE,
      urls: [MAP_URL, STYLE_URL],
   }]);
});


test('Test_Register_TestNoServiceWorker_ExpectNoError', () => {
   const originalNavigator = globalThis.navigator;

   Object.defineProperty(globalThis, 'navigator', {
      configurable: true,
      value: {},
   });

   using cleanup = deferCleanup(() => {
      Object.defineProperty(globalThis, 'navigator', {
         configurable: true,
         value: originalNavigator,
      });
   });

   ServiceWorkerRegistration.register();
});


test('Test_AfterPageLoad_TestLoadingDocument_ExpectDefersUntilLoadEvent', () => {
   const originalWindow = globalThis.window;
   const originalDocument = globalThis.document;
   const listeners = new Map();
   let ran = false;

   globalThis.document = { readyState: 'loading' };
   globalThis.window = {
      addEventListener(type, handler) {
         listeners.set(type, handler);
      },
   };

   using cleanup = deferCleanup(() => {
      globalThis.window = originalWindow;
      globalThis.document = originalDocument;
   });

   ServiceWorkerRegistration.afterPageLoad(() => {
      ran = true;
   });

   assert.equal(ran, false);
   listeners.get('load')();
   assert.equal(ran, true);
});


test('Test_WarmAsset_TestUncontrolledPage_ExpectPostsAssetUrl', async () => {
   const originalNavigator = globalThis.navigator;
   const originalWindow = globalThis.window;
   const posted = [];
   const ready = Promise.resolve({
      active: {
         postMessage(message) {
            posted.push(message);
         },
      },
   });

   Object.defineProperty(globalThis, 'navigator', {
      configurable: true,
      value: {
         serviceWorker: {
            controller: null,
            ready,
         },
      },
   });
   globalThis.window = { location: { origin: ORIGIN, href: MAP_URL } };

   using cleanup = deferCleanup(() => {
      Object.defineProperty(globalThis, 'navigator', {
         configurable: true,
         value: originalNavigator,
      });
      globalThis.window = originalWindow;
   });

   ServiceWorkerRegistration.warmAsset('../images/map/zoo-map.svg');
   await ready;

   assert.deepEqual(posted, [{
      type: ServiceWorker.WARM_CACHE_MESSAGE,
      urls: [`${ORIGIN}/images/map/zoo-map.svg`],
   }]);
});
