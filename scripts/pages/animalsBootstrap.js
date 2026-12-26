import { AnimalsRouter } from '../animals/animalsRouter.js';
import { PointerFocusMarker } from '../shared/pointerFocusMarker.js';

export class AnimalsBootstrap {
   static initAnimalsPage() {
      PointerFocusMarker.bindTextInputs();

      const listEl = document.querySelector('.list');
      if (!listEl) return;

      const router = AnimalsRouter.createAnimalsRouter({ listEl });
      router.start();
   }

   static {
      document.addEventListener('DOMContentLoaded', () => {
         AnimalsBootstrap.initAnimalsPage();
      });
   }
}
