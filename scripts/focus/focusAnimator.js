import { MapCenterHelper } from './mapCenterHelper.js';

export class FocusAnimator {
   static FOCUS_ZOOM_LEVEL = 3;

   static focusMarker({
      panzoom,
      marker,
      viewportEl,
      tooltip,
      mapInner,
      matchFn,
      items,
   }) {
      if (!panzoom || !marker || !viewportEl || !tooltip) {
         return;
      }

      panzoom.zoom(FocusAnimator.FOCUS_ZOOM_LEVEL, { animate: false });

      FocusAnimator.placeMarker({ panzoom, marker, viewportEl, tooltip, mapInner }, () => {
         tooltip.open(marker, items || marker.__items || [], { moveFocus: true, showNameLabel: true });
         tooltip.jumpTo(matchFn);
      });
   }

   static placeMarker({ panzoom, marker, viewportEl, tooltip, mapInner }, showTooltip) {
      requestAnimationFrame(() => {
         MapCenterHelper.centerMarkerWithContain(panzoom, marker, viewportEl);

         requestAnimationFrame(() => {
            MapCenterHelper.centerMarkerWithContain(panzoom, marker, viewportEl);
            showTooltip();
            MapCenterHelper.uncoverMarker(panzoom, marker, viewportEl, tooltip.tooltipEl, mapInner);
         });
      });
   }
}
