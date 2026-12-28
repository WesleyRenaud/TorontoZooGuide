import { CoordinateEditor } from './coordinateEditor.js';
import { MarkerBuilder } from './markerBuilder.js';
import { MarkerGrouper } from './markerGrouper.js';
import { MarkerKeyboardNavigation } from './markerKeyboardNavigation.js';
import { MarkerLayerHelper } from './markerLayerHelper.js';
import { MarkerTargetSizer } from './markerTargetSizer.js';

export class MarkerController {
   static createMarkerLayer({
      markerSurface,
      tooltip,
      hover,
      enableCoordinateEditing = false,
      panzoom,
      viewportEl,
   }) {
      const markerElsByCoord = new Map();
      const keyboard = viewportEl && !enableCoordinateEditing
         ? new MarkerKeyboardNavigation(markerSurface, markerElsByCoord, viewportEl, panzoom)
         : null;

      function clear() {
         MarkerLayerHelper.removeRenderedMarkers(markerSurface);
         markerElsByCoord.clear();
         hover?.hide?.();
      }

      function createMarkerGroupElement(group) {
         const markerEl = MarkerBuilder.createMarkerElement(group);

         markerElsByCoord.set(group.key, markerEl);

         MarkerBuilder.bindMarkerInteractions({
            markerEl,
            group,
            mapInner: markerSurface,
            tooltip,
            hover,
            enableCoordinateEditing,
            enableMarkerCoordinateEditing: CoordinateEditor.enableMarkerCoordinateEditing,
         });
         keyboard?.bindMarker(group.key, markerEl);

         return markerEl;
      }

      function buildMarkerFragment(items) {
         const fragment = document.createDocumentFragment();
         const markerMap = MarkerGrouper.groupMarkersByCoordinate(items);

         markerMap.forEach((group) => {
            if (MarkerLayerHelper.shouldRenderMarkerGroup(group)) {
               fragment.appendChild(createMarkerGroupElement(group));
            }
         });

         return fragment;
      }

      function applyTargetSizes() {
         MarkerTargetSizer.applyToMarkers(getAllMarkers());
      }

      function watchLayerSize() {
         if (typeof ResizeObserver !== 'function') {
            return;
         }

         new ResizeObserver(applyTargetSizes).observe(markerSurface);
      }

      function render(items) {
         const hadMarkerFocus = keyboard?.hasFocus();
         clear();
         markerSurface.appendChild(buildMarkerFragment(items));
         applyTargetSizes();
         keyboard?.updateTabStop(hadMarkerFocus);
      }

      function getMarkerByCoord(key) {
         return markerElsByCoord.get(key) || null;
      }

      function getAllMarkers() {
         return Array.from(markerElsByCoord.values());
      }

      watchLayerSize();

      return { render, getMarkerByCoord, getAllMarkers };
   }
}
