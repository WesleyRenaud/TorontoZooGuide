import { AnimalsRouter } from '../animals/animalsRouter.js';
import { OfflineRecovery } from '../offline/offlineRecovery.js';
import { ServiceWorkerRegistration } from '../offline/serviceWorkerRegistration.js';
import { PageNavigator } from '../shared/pageNavigator.js';
import { PointerFocusMarker } from '../shared/pointerFocusMarker.js';

export class AnimalsBootstrap {
   static initAnimalsPage() {
      PointerFocusMarker.bindTextInputs();
      PageNavigator.bind();
      ServiceWorkerRegistration.register();

      const listEl = document.querySelector('.list');
      if (!listEl) return;

      const router = AnimalsRouter.createAnimalsRouter({ listEl });
      void OfflineRecovery.runWithRetry(() => router.start());
   }

   static {
      document.addEventListener('DOMContentLoaded', () => {
         AnimalsBootstrap.initAnimalsPage();
      });
   }
}
