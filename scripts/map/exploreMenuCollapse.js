import { DisclosureBinder } from '../shared/disclosureBinder.js';
import { Strings } from '../strings.js';

export class ExploreMenuCollapse {
   static COLLAPSED_CLASS = 'is-collapsed';
   static TOGGLE_ID = 'exploreMenuToggle';
   static PANEL_ID = 'exploreMenu';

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
}
