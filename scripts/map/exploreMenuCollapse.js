import { DisclosureBinder } from '../shared/disclosureBinder.js';
import { Strings } from '../strings.js';

export class ExploreMenuCollapse {
   static COLLAPSED_CLASS = 'is-collapsed';
   static TOGGLE_ID = 'exploreMenuToggle';
   static PANEL_ID = 'exploreMenu';
   static MAP_CONTAINER_SELECTOR = '.map-container';
   static MAP_ID = 'mapInner';
   static MOBILE_LAYOUT_QUERY = '(max-width: 42rem)';

   static bind() {
      const toggle = document.getElementById(ExploreMenuCollapse.TOGGLE_ID);
      const panel = document.getElementById(ExploreMenuCollapse.PANEL_ID);

      if (!toggle || !panel) {
         return;
      }

      ExploreMenuCollapse.sync(toggle, panel);
      toggle.addEventListener('click', () => {
         panel.classList.toggle(ExploreMenuCollapse.COLLAPSED_CLASS);
         ExploreMenuCollapse.sync(toggle, panel);
      });
   }

   static sync(toggle, panel) {
      const isCollapsed = panel.classList.contains(ExploreMenuCollapse.COLLAPSED_CLASS);

      DisclosureBinder.syncExpanded(toggle, !isCollapsed);
      toggle.setAttribute(
         'aria-label',
         isCollapsed ? Strings.map.showExploreMenu : Strings.map.hideExploreMenu,
      );
   }

   static collapseAndShowMap() {
      const toggle = document.getElementById(ExploreMenuCollapse.TOGGLE_ID);
      const panel = document.getElementById(ExploreMenuCollapse.PANEL_ID);

      if (!toggle || !panel || !window.matchMedia(ExploreMenuCollapse.MOBILE_LAYOUT_QUERY).matches) {
         return;
      }

      panel.classList.add(ExploreMenuCollapse.COLLAPSED_CLASS);
      ExploreMenuCollapse.sync(toggle, panel);
      document.querySelector(ExploreMenuCollapse.MAP_CONTAINER_SELECTOR)?.scrollIntoView({ block: 'start' });
      document.getElementById(ExploreMenuCollapse.MAP_ID)?.focus({ preventScroll: true });
   }
}
