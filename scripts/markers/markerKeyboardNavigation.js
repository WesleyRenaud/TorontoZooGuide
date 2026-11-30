import { MapCenterHelper } from '../focus/mapCenterHelper.js';
import { MarkerTargetSizer } from './markerTargetSizer.js';

export class MarkerKeyboardNavigation {
   static DIRECTIONS = new Map([
      ['ArrowLeft', [-1, 0]],
      ['ArrowRight', [1, 0]],
      ['ArrowUp', [0, -1]],
      ['ArrowDown', [0, 1]],
   ]);

   constructor(markerSurface, markers, viewportEl, panzoom) {
      this.markers = markers;
      this.viewportEl = viewportEl;
      this.panzoom = panzoom;
      this.activeKey = null;
      markerSurface.addEventListener('keydown', (event) => this.handleKeydown(event));
   }

   hasFocus() {
      const marker = this.markers.get(this.activeKey);
      return Boolean(marker && marker === document.activeElement);
   }

   bindMarker(key, marker) {
      if (marker.getAttribute('tabindex') !== '0') {
         return;
      }

      marker.tabIndex = -1;
      marker.addEventListener('focus', () => {
         this.setTabStop(key, marker);
         if (marker.matches(':focus-visible')) {
            MapCenterHelper.revealMarker(this.panzoom, marker, this.viewportEl);
         }
      });
   }

   setTabStop(key, marker) {
      const previous = this.markers.get(this.activeKey);
      if (previous) previous.tabIndex = -1;
      this.activeKey = key;
      marker.tabIndex = 0;
   }

   updateTabStop(hadMarkerFocus) {
      const markers = [...this.markers].filter(([, marker]) => marker.hasAttribute('tabindex'));
      const entry = markers.find(([key]) => key === this.activeKey) ?? this.closestToViewportCenter(markers);

      if (entry) {
         const [key, marker] = entry;
         this.setTabStop(key, marker);
         marker.setAttribute('aria-describedby', 'mapMarkerKeyboardHint');
         if (hadMarkerFocus) marker.focus({ preventScroll: true });
      } else if (hadMarkerFocus) {
         this.viewportEl.focus({ preventScroll: true });
      }
   }

   closestToViewportCenter(markers) {
      const viewport = this.viewportEl.getBoundingClientRect();
      const x = viewport.left + viewport.width / 2;
      const y = viewport.top + viewport.height / 2;
      let nearest;
      let bestDistance = Infinity;

      for (const entry of markers) {
         const rect = entry[1].getBoundingClientRect();
         const distance = Math.hypot(rect.left + rect.width / 2 - x, rect.top + rect.height / 2 - y);
         if (distance < bestDistance) {
            nearest = entry;
            bestDistance = distance;
         }
      }

      return nearest;
   }

   handleKeydown(event) {
      const direction = MarkerKeyboardNavigation.DIRECTIONS.get(event.key);
      const current = this.markers.get(this.activeKey);
      if (!direction || !current || event.target !== current || event.defaultPrevented
         || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) {
         return;
      }

      event.preventDefault();
      const next = MarkerKeyboardNavigation.findNext(current, this.markers.values(), direction);
      next?.focus({ preventScroll: true });
   }

   static findNext(current, markers, [horizontal, vertical]) {
      const origin = MarkerTargetSizer.readCenter(current);
      let nearest;
      let bestDistance = Infinity;

      for (const marker of markers) {
         if (!marker.hasAttribute('tabindex')) continue;
         const { x, y } = MarkerTargetSizer.readCenter(marker);
         const dx = x - origin.x;
         const dy = y - origin.y;
         const forward = horizontal * dx + vertical * dy;
         if (forward <= 0) continue;

         const sideways = vertical * dx + horizontal * dy;
         // Prefer nearby markers that are aligned with the pressed arrow.
         const distance = Math.hypot(forward, 2 * sideways);
         if (distance < bestDistance) {
            nearest = marker;
            bestDistance = distance;
         }
      }

      return nearest;
   }
}
