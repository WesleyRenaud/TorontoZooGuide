import { HoverTooltipPositioner } from './hoverTooltipPositioner.js';

export class HoverFragment {
   static createHoverTooltip(hoverTooltipEl) {
      let anchorEl = null;
      let selectedLabel = null;
      let watchingPointer = false;

      function place() {
         if (!hoverTooltipEl || !anchorEl?.getBoundingClientRect) return;
         if (!HoverTooltipPositioner.isTooltipVisible(hoverTooltipEl)) return;

         if (anchorEl.isConnected === false) {
            endHover();
            return;
         }

         const position = HoverTooltipPositioner.calculateTooltipPosition(
            anchorEl.getBoundingClientRect(),
            hoverTooltipEl.getBoundingClientRect(),
            HoverTooltipPositioner.pageZoom(hoverTooltipEl)
         );

         HoverTooltipPositioner.applyTooltipPosition(hoverTooltipEl, position);
      }

      function show(text, markerEl) {
         if (!hoverTooltipEl) return;

         stopWatchingPointer();

         hoverTooltipEl.textContent = text || '';
         hoverTooltipEl.style.display = text ? 'block' : 'none';
         anchorEl = markerEl?.getBoundingClientRect ? markerEl : null;

         if (anchorEl) place();
      }

      function select(text, markerEl) {
         selectedLabel = { text, markerEl };
         show(text, markerEl);
      }

      function hide() {
         if (!hoverTooltipEl) return;
         selectedLabel = null;
         hoverTooltipEl.style.display = 'none';
         anchorEl = null;
         stopWatchingPointer();
      }

      function endHover() {
         if (selectedLabel && anchorEl !== selectedLabel.markerEl) {
            show(selectedLabel.text, selectedLabel.markerEl);
            return;
         }

         hide();
      }

      function isBetween(value, first, second) {
         return value >= Math.min(first, second) && value <= Math.max(first, second);
      }

      function isOverMarkerOrLabel(x, y) {
         const markerRect = anchorEl.getBoundingClientRect();
         const labelRect = hoverTooltipEl.getBoundingClientRect();

         const overMarker = isBetween(x, markerRect.left, markerRect.right)
            && isBetween(y, markerRect.top, markerRect.bottom);
         const overLabelColumn = isBetween(x, labelRect.left, labelRect.right)
            && isBetween(y, Math.min(labelRect.top, markerRect.top), Math.max(labelRect.bottom, markerRect.bottom));

         return overMarker || overLabelColumn;
      }

      function handlePointerMove(event) {
         if (anchorEl && isOverMarkerOrLabel(event.clientX, event.clientY)) {
            return;
         }

         endHover();
      }

      function stopWatchingPointer() {
         if (!watchingPointer) return;
         document.removeEventListener('pointermove', handlePointerMove);
         watchingPointer = false;
      }

      function leave(event) {
         if (!anchorEl || !HoverTooltipPositioner.isTooltipVisible(hoverTooltipEl)) {
            endHover();
            return;
         }

         if (!isOverMarkerOrLabel(event.clientX, event.clientY)) {
            endHover();
            return;
         }

         if (watchingPointer) return;
         document.addEventListener('pointermove', handlePointerMove);
         watchingPointer = true;
      }

      function handleKeydown(event) {
         if (event.key !== 'Escape') {
            return;
         }

         hide();
      }

      function move() {}

      function reposition() {
         place();
      }

      document.addEventListener('keydown', handleKeydown);

      return { show, select, hide, move, reposition, leave };
   }
}
