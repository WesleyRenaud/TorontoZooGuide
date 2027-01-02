import { FocusAnimator } from './focusAnimator.js';
import { FocusTargetFinder } from './focusTargetFinder.js';
import { ItemType } from '../shared/enums/itemType.js';

export class FocusController {
   static createFocusController({
      panzoom,
      getMarkerByCoord,
      getViewportEl,
      tooltip,
      mapInner,
      getAllMarkers,
   }) {
      function getViewport() {
         return typeof getViewportEl === 'function'
            ? getViewportEl()
            : null;
      }

      function getMarkers() {
         return (
            typeof getAllMarkers === 'function'
               ? getAllMarkers()
               : []
         ) || [];
      }

      function focusResolvedTarget(target, matchFn, viewportEl) {
         if (!target?.marker || !viewportEl) {
            return false;
         }

         FocusAnimator.focusMarker({
            panzoom,
            marker: target.marker,
            viewportEl,
            tooltip,
            mapInner,
            matchFn,
            items: target.items,
         });

         return true;
      }

      function resolveTargetByCoordinates(x, y, typeKey, matchFn) {
         const marker = FocusTargetFinder.findMarkerByCoordinates({
            x,
            y,
            getMarkerByCoord,
         });

         if (!marker) {
            return null;
         }

         for (const item of marker.__items) {
            if (item.type !== typeKey) {
               continue;
            }

            if (typeKey === ItemType.ANIMAL && !matchFn(item)) {
               continue;
            }

            return {
               marker,
               items: marker.__items,
            };
         }

         return null;
      }

      function resolveTargetByScan(typeKey, matchFn, viewportEl) {
         const markers = getMarkers();

         if (!markers.length || !viewportEl) {
            return null;
         }

         return FocusTargetFinder.findBestMarkerByScan({
            typeKey,
            matchFn,
            markers,
            viewportEl,
         });
      }

      function resolveFocusTarget(row, typeKey, matchFn, viewportEl) {
         const x = row.x_coord ?? null;
         const y = row.y_coord ?? null;

         if (x != null && y != null) {
            return resolveTargetByCoordinates(x, y, typeKey, matchFn);
         }

         return resolveTargetByScan(typeKey, matchFn, viewportEl);
      }

      function focus({ row, type }) {
         if (!row) {
            return false;
         }

         const viewportEl = getViewport();

         if (!viewportEl) {
            return false;
         }

         const { typeKey, matchFn } = FocusTargetFinder.createFocusMatch(row, type);
         const target = resolveFocusTarget(row, typeKey, matchFn, viewportEl);

         if (!target) {
            return false;
         }

         return focusResolvedTarget(target, matchFn, viewportEl);
      }

      return { focus };
   }
}
