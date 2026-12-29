import { CenterPanHelper } from './centerPanHelper.js';
import { AppConfig } from '../config/appConfig.js';
import { HoverTooltipPositioner } from '../markers/hoverTooltipPositioner.js';
import { RectOverlap } from '../shared/rectOverlap.js';
import { PositionFragment } from '../tooltips/positionFragment.js';

export class MapCenterHelper {
   static revealOffset(start, end, viewStart, viewEnd, padding) {
      const minimum = viewStart + padding - start;
      const maximum = viewEnd - padding - end;
      return minimum > maximum ? (minimum + maximum) / 2 : Math.max(minimum, Math.min(0, maximum));
   }

   static revealMarker(panzoom, marker, viewportEl) {
      if (!panzoom) return;

      const viewport = viewportEl.getBoundingClientRect();
      const rect = marker.getBoundingClientRect();
      const scale = panzoom.getScale() * (viewport.width / viewportEl.clientWidth || 1);
      const style = getComputedStyle(marker);
      const padding = (parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset) + 1) * scale;
      const dx = MapCenterHelper.revealOffset(rect.left, rect.right, viewport.left, viewport.right, padding);
      const dy = MapCenterHelper.revealOffset(rect.top, rect.bottom, viewport.top, viewport.bottom, padding);

      if (dx || dy) {
         const { x, y } = CenterPanHelper.getPanXY(panzoom);
         panzoom.pan(x + dx / scale, y + dy / scale, { animate: false });
      }
   }

   static centerMarkerWithContain(panzoom, markerEl, viewportEl, offsetX = 0, offsetY = 0) {
      if (!panzoom || !markerEl || !viewportEl) return;

      const prevContain = panzoom?.options?.contain ?? AppConfig.DEFAULT_MAP_CONTAIN;

      const markerRect = markerEl.getBoundingClientRect();
      const viewportRect = viewportEl.getBoundingClientRect();

      const markerCenterX = markerRect.left + markerRect.width / 2;
      const markerCenterY = markerRect.top + markerRect.height / 2;

      const viewportCenterX = viewportRect.left + viewportRect.width / 2;
      const viewportCenterY = viewportRect.top + viewportRect.height / 2;

      const dx = viewportCenterX - markerCenterX + offsetX;
      const dy = viewportCenterY - markerCenterY + offsetY;

      const scale = ((typeof panzoom.getScale === 'function' ? panzoom.getScale() : 1) || 1) * HoverTooltipPositioner.pageZoom(viewportEl);
      const panDx = dx / scale;
      const panDy = dy / scale;

      const pan = CenterPanHelper.getPanXY(panzoom);
      const targetX = pan.x + panDx;
      const targetY = pan.y + panDy;

      CenterPanHelper.setContain(panzoom, CenterPanHelper.FOCUS_CONTAIN);
      panzoom.pan(targetX, targetY, { animate: false });

      CenterPanHelper.setContain(panzoom, prevContain);
      panzoom.pan(targetX, targetY, { animate: false });
      CenterPanHelper.clampNow(panzoom);
   }

   static uncoverMarker(panzoom, markerEl, viewportEl, tooltipEl, mapInner) {
      const markerRect = markerEl.getBoundingClientRect();
      const tooltipRect = tooltipEl.getBoundingClientRect();

      if (!RectOverlap.overlaps(markerRect, tooltipRect)) {
         return;
      }

      const mapRect = mapInner.getBoundingClientRect();
      const { PADDING: padding, GAP: gap } = PositionFragment;
      const markerBottomAbovePopup = mapRect.bottom - padding - tooltipRect.height - gap;

      if (markerBottomAbovePopup - markerRect.height >= mapRect.top + padding) {
         const shiftUp = markerBottomAbovePopup - markerRect.bottom;
         MapCenterHelper.centerMarkerWithContain(panzoom, markerEl, viewportEl, 0, shiftUp);
         return;
      }

      if (mapRect.right - padding - markerRect.width - gap - tooltipRect.width >= mapRect.left + padding) {
         const shiftRight = mapRect.right - padding - markerRect.right;
         MapCenterHelper.centerMarkerWithContain(panzoom, markerEl, viewportEl, shiftRight, 0);
         return;
      }
   }
}
