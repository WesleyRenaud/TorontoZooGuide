export class PositionFragment {
   static positionTooltip(tooltipEl, markerEl) {
      const rect = markerEl.getBoundingClientRect();
      const tooltipRect = tooltipEl.getBoundingClientRect();
      const padding = 12;
      const gap = 12;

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

      tooltipEl.style.left = `${left}px`;
      tooltipEl.style.top = `${top}px`;
   }
}
