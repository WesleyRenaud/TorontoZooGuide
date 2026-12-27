import { PanzoomLabelPresenter } from './panzoomLabelPresenter.js';

export class PanzoomAdapter {
   static PANZOOM_SCALE_RANGE = Object.freeze({
      minScale: 1,
      maxScale: 10,
   });

   static STACKED_LAYOUT_QUERY = '(max-width: 42rem)';

   static DEFAULT_TOUCH_ACTION = 'none';

   static STACKED_TOUCH_ACTION = 'pan-y';

   static suppressAuxiliaryPointer(event) {
      if (event.button === 0) {
         return;
      }

      event.stopImmediatePropagation();
   }

   static suppressMapDrag(event) {
      event.preventDefault();
   }

   static isStackedLayout() {
      return window.matchMedia(PanzoomAdapter.STACKED_LAYOUT_QUERY).matches;
   }

   static handleWheel(event, panzoom) {
      if (!event.ctrlKey && !event.metaKey && PanzoomAdapter.isStackedLayout()) {
         return;
      }

      panzoom.zoomWithWheel(event);
   }

   static syncTouchAction(panzoom) {
      if (PanzoomAdapter.isStackedLayout() && panzoom.getScale() === 1) {
         panzoom.setOptions({ touchAction: PanzoomAdapter.STACKED_TOUCH_ACTION });
         return;
      }

      panzoom.setOptions({ touchAction: PanzoomAdapter.DEFAULT_TOUCH_ACTION });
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

      PanzoomAdapter.syncTouchAction(panzoom);
      window.matchMedia(PanzoomAdapter.STACKED_LAYOUT_QUERY).addEventListener('change', () => {
         PanzoomAdapter.syncTouchAction(panzoom);
      });
      mapInner.addEventListener('panzoomzoom', () => {
         PanzoomAdapter.syncTouchAction(panzoom);
      });
      mapInner.addEventListener('panzoomreset', () => {
         PanzoomAdapter.syncTouchAction(panzoom);
      });

      mapInner.parentElement.addEventListener('wheel', (event) => {
         PanzoomAdapter.handleWheel(event, panzoom);
      }, { passive: false });
      const updateSvgLabelVisibility = PanzoomLabelPresenter.createSvgLabelVisibilityHandler(
         mapInner,
         panzoom
      );

      mapInner.addEventListener('panzoomchange', updateSvgLabelVisibility);
      updateSvgLabelVisibility();

      return panzoom;
   }
}
