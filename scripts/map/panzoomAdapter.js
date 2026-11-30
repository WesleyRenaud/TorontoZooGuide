import { PanzoomLabelPresenter } from './panzoomLabelPresenter.js';

export class PanzoomAdapter {
   static PANZOOM_SCALE_RANGE = Object.freeze({
      minScale: 1,
      maxScale: 10,
   });

   static suppressAuxiliaryPointer(event) {
      if (event.button === 0) {
         return;
      }

      event.stopImmediatePropagation();
   }

   static suppressMapDrag(event) {
      event.preventDefault();
   }

   static createPanzoom(mapInner, { contain, startX = 0, startY = 0 }) {
      mapInner.addEventListener('pointerdown', PanzoomAdapter.suppressAuxiliaryPointer);
      mapInner.addEventListener('dragstart', PanzoomAdapter.suppressMapDrag);
      const panzoom = globalThis.Panzoom(mapInner, {
         ...PanzoomAdapter.PANZOOM_SCALE_RANGE,
         overflow: 'clip',
         contain,
         startX,
         startY,
      });

      mapInner.parentElement.addEventListener('wheel', panzoom.zoomWithWheel);
      const updateSvgLabelVisibility = PanzoomLabelPresenter.createSvgLabelVisibilityHandler(
         mapInner,
         panzoom
      );

      mapInner.addEventListener('panzoomchange', updateSvgLabelVisibility);
      updateSvgLabelVisibility();

      return panzoom;
   }
}
