import { ServiceWorker } from './serviceWorker.js';

export class ServiceWorkerRegistration {
   static register() {
      if (!navigator.serviceWorker) {
         return;
      }

      const wasControlled = Boolean(navigator.serviceWorker.controller);

      void navigator.serviceWorker.register(ServiceWorker.SCRIPT_PATH, {
         type: 'module',
      }).catch(() => null);

      if (!wasControlled) {
         void navigator.serviceWorker.ready.then((registration) => {
            ServiceWorkerRegistration.afterPageLoad(() => {
               ServiceWorkerRegistration.postWarmMessage(registration, ServiceWorkerRegistration.collectPageUrls());
            });
         });
      }
   }

   static warmAsset(path) {
      if (!navigator.serviceWorker || navigator.serviceWorker.controller) {
         return;
      }

      const url = new URL(path, window.location.href).href;

      void navigator.serviceWorker.ready.then((registration) => {
         ServiceWorkerRegistration.postWarmMessage(registration, [url]);
      });
   }

   static afterPageLoad(callback) {
      if (document.readyState !== 'complete') {
         window.addEventListener('load', callback, { once: true });
         return;
      }

      callback();
   }

   static postWarmMessage(registration, urls) {
      registration.active.postMessage({
         type: ServiceWorker.WARM_CACHE_MESSAGE,
         urls,
      });
   }

   static collectPageUrls() {
      const origin = window.location.origin;
      const urls = new Set([window.location.href]);

      for (const element of document.querySelectorAll('link[href], script[src], img[src]')) {
         const url = element.href || element.src;

         if (url && ServiceWorker.isCacheableUrl(url, origin)) {
            urls.add(url);
         }
      }

      for (const entry of performance.getEntriesByType('resource')) {
         if (ServiceWorker.isCacheableUrl(entry.name, origin)) {
            urls.add(entry.name);
         }
      }

      return [...urls];
   }
}
