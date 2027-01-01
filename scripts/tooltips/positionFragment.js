import { HoverTooltipPositioner } from '../markers/hoverTooltipPositioner.js';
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
      } else if (rect.right + width + padding <= mapRect.right) {
         left = mapRect.right - parentRect.left - width - padding;
      } else if (rect.left - width - padding >= mapRect.left) {
         left = mapRect.left - parentRect.left + padding;
      }

      if (left == null) {
         return null;
      }

      const minTop = Math.max(padding, padding - parentRect.top, mapRect.top - parentRect.top + padding);
      const maxTop = Math.min(mapRect.bottom, window.innerHeight) - parentRect.top - tooltipRect.height - padding;
      const centredTop = (rect.top + rect.bottom) / 2 - parentRect.top - tooltipRect.height / 2;

      return {
         left,
         top: Math.max(minTop, Math.min(Math.max(minTop, maxTop), centredTop)),
      };
   }

   static pointAtMarker(tooltipEl, markerRect, left, top, size) {
      const popup = tooltipEl.getBoundingClientRect();

      if (RectOverlap.overlaps(markerRect, popup)) {
         delete tooltipEl.dataset.pointer;
         return;
      }

      const gapBelow = markerRect.top - popup.bottom;
      const gapAbove = popup.top - markerRect.bottom;
      const gapRight = markerRect.left - popup.right;
      const gapLeft = popup.left - markerRect.right;
      const gap = PositionFragment.GAP;

      let side;
      let pointerLeft;
      let pointerTop;

      if (Math.max(gapBelow, gapAbove) >= Math.max(gapRight, gapLeft)) {
         side = gapBelow >= gapAbove ? 'bottom' : 'top';
         const centre = markerRect.left + markerRect.width / 2 - popup.left;
         pointerLeft = left + Math.max(gap, Math.min(popup.width - gap, centre));
         pointerTop = side === 'bottom' ? top + size.height : top;
      } else {
         side = gapRight >= gapLeft ? 'right' : 'left';
         const centre = markerRect.top + markerRect.height / 2 - popup.top;
         pointerLeft = side === 'right' ? left + size.width : left;
         pointerTop = top + Math.max(gap, Math.min(popup.height - gap, centre));
      }

      let pointerEl = tooltipEl.nextElementSibling;

      if (pointerEl?.className !== 'tooltip-pointer') {
         pointerEl = document.createElement('div');
         pointerEl.className = 'tooltip-pointer';
         pointerEl.setAttribute('aria-hidden', 'true');
         tooltipEl.after(pointerEl);
      }

      const zoom = HoverTooltipPositioner.pageZoom(tooltipEl);
      tooltipEl.dataset.pointer = side;
      pointerEl.dataset.pointer = side;
      pointerEl.style.left = `${pointerLeft / zoom}px`;
      pointerEl.style.top = `${pointerTop / zoom}px`;
   }

   static revealTooltip(tooltipEl) {
      const { bottom } = tooltipEl.getBoundingClientRect();

      if (bottom > window.innerHeight) {
         window.scrollBy(0, bottom - window.innerHeight + PositionFragment.PADDING);
      }
   }

   static positionTooltip(tooltipEl, markerEl, mapInner) {
      const rect = markerEl.getBoundingClientRect();
      const tooltipRect = tooltipEl.getBoundingClientRect();
      const { PADDING: padding, GAP: gap } = PositionFragment;

      const parent = tooltipEl.offsetParent || tooltipEl.parentElement;
      const parentRect = parent.getBoundingClientRect();

      let left = (rect.left + rect.width / 2) - parentRect.left - (tooltipRect.width / 2);
      let top = rect.top - parentRect.top - tooltipRect.height - gap;

      const minTop = Math.max(padding, padding - parentRect.top, mapInner.getBoundingClientRect().top - parentRect.top + padding);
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

      const zoom = HoverTooltipPositioner.pageZoom(tooltipEl);
      tooltipEl.style.left = `${left / zoom}px`;
      tooltipEl.style.top = `${top / zoom}px`;
      PositionFragment.pointAtMarker(tooltipEl, rect, left, top, tooltipRect);
   }
}
