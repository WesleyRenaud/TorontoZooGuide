import { RectOverlap } from '../shared/rectOverlap.js';

export class PositionFragment {
   static PADDING = 12;
   static GAP = 12;

   static besideMarker(mapInner, tooltipRect, rect, parentRect) {
      const { PADDING: padding, GAP: gap } = PositionFragment;
      const mapRect = mapInner.getBoundingClientRect();
      const width = tooltipRect.width;
      let left = null;

      if (rect.right + gap + width <= mapRect.right - padding) {
         left = rect.right - parentRect.left + gap;
      } else if (rect.left - gap - width >= mapRect.left + padding) {
         left = rect.left - parentRect.left - width - gap;
      } else if (rect.right + width <= mapRect.right) {
         left = mapRect.right - parentRect.left - width;
      } else if (rect.left - width >= mapRect.left) {
         left = mapRect.left - parentRect.left;
      }

      if (left == null) {
         return null;
      }

      const minTop = Math.max(padding, mapRect.top - parentRect.top + padding);
      const maxTop = Math.min(mapRect.bottom, window.innerHeight) - parentRect.top - tooltipRect.height - padding;
      const centredTop = (rect.top + rect.bottom) / 2 - parentRect.top - tooltipRect.height / 2;

      return {
         left,
         top: Math.max(minTop, Math.min(Math.max(minTop, maxTop), centredTop)),
      };
   }

   static positionTooltip(tooltipEl, markerEl, mapInner) {
      const rect = markerEl.getBoundingClientRect();
      const tooltipRect = tooltipEl.getBoundingClientRect();
      const { PADDING: padding, GAP: gap } = PositionFragment;

      const parent = tooltipEl.offsetParent || tooltipEl.parentElement;
      const parentRect = parent.getBoundingClientRect();

      let left = (rect.left + rect.width / 2) - parentRect.left - (tooltipRect.width / 2);
      let top = rect.top - parentRect.top - tooltipRect.height - gap;

      const minTop = Math.max(padding, padding - parentRect.top);
      if (top < minTop) {
         top = (rect.bottom - parentRect.top) + gap;
      }

      const maxLeft = parentRect.width - tooltipRect.width - padding;
      const maxTop = Math.min(
         parentRect.height - tooltipRect.height - padding,
         window.innerHeight - parentRect.top - tooltipRect.height - padding
      );

      left = Math.max(padding, Math.min(maxLeft, left));
      top = Math.max(minTop, Math.min(maxTop, top));

      const popupRect = {
         left: parentRect.left + left,
         right: parentRect.left + left + tooltipRect.width,
         top: parentRect.top + top,
         bottom: parentRect.top + top + tooltipRect.height,
      };
      const beside = RectOverlap.overlaps(rect, popupRect)
         ? PositionFragment.besideMarker(mapInner, tooltipRect, rect, parentRect)
         : null;

      if (beside) {
         ({ left, top } = beside);
      }

      tooltipEl.style.left = `${left}px`;
      tooltipEl.style.top = `${top}px`;
   }
}
