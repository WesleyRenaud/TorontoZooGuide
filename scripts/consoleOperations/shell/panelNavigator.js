import { PanelNavigatorUrlHelper } from './panelNavigatorUrlHelper.js';
export class PanelNavigator {
   static ACTIVE_CONSOLE_PANEL_QUERY_PARAM = 'panel';
   static PANEL_HEADING_SELECTOR = '.console-operations-panel-title';

   static isConsoleMenuButtonFocused(doc, panelEl) {
      if (!panelEl) {
         return false;
      }

      return Array.from(doc.querySelectorAll('.console-operations-menu-btn'))
         .some(button => (
            button.dataset.panelTarget === panelEl.id
            && button === doc.activeElement
         ));
   }

   static focusConsolePanelHeading(panelEl) {
      if (!panelEl || typeof panelEl.querySelector !== 'function') {
         return;
      }

      const headingEl = panelEl.querySelector(PanelNavigator.PANEL_HEADING_SELECTOR);

      if (!headingEl) {
         return;
      }

      headingEl.setAttribute('tabindex', '-1');
      headingEl.focus();
   }

   static clearConsoleMenuButtonSelection(doc = document) {
      doc
         .querySelectorAll('.console-operations-menu-btn')
         .forEach(button => {
            button.classList.remove('active');
            button.removeAttribute('aria-current');
         });
   }

   static clearConsolePanelUrlParam(options = {}) {
      PanelNavigatorUrlHelper.updateConsolePanelUrl('', options);
   }

   static createConsolePanelNavigator(
      doc = document,
      urlOptions = {}
   ) {
      function activatePanel(panelEl) {
         const openedFromMenuButton = PanelNavigator.isConsoleMenuButtonFocused(doc, panelEl);

         doc
            .querySelectorAll('.console-operations-panel')
            .forEach(panel => panel.classList.remove('active'));

         panelEl?.classList.add('active');
         PanelNavigatorUrlHelper.updateConsolePanelUrl(panelEl?.id, urlOptions);

         doc
            .querySelectorAll('.console-operations-menu-btn')
            .forEach(button => {
               const isActive = button.dataset.panelTarget === panelEl?.id;

               button.classList.toggle('active', isActive);

               if (isActive) {
                  button.setAttribute('aria-current', 'page');
               }
               else {
                  button.removeAttribute('aria-current');
               }
            });

         if (openedFromMenuButton) {
            PanelNavigator.focusConsolePanelHeading(panelEl);
         }
      }

      function hidePanels() {
         doc
            .querySelectorAll('.console-operations-panel')
            .forEach(panel => panel.classList.remove('active'));

         PanelNavigator.clearConsoleMenuButtonSelection(doc);

         PanelNavigator.clearConsolePanelUrlParam(urlOptions);
      }

      function restorePanelFromUrl() {
         const panelId = PanelNavigatorUrlHelper.getPanelIdFromUrl(urlOptions.location);
         const button = PanelNavigatorUrlHelper.findMenuButtonForPanel(doc, panelId);

         if (button) {
            button.click();
         }
      }

      return {
         activatePanel,
         hidePanels,
         restorePanelFromUrl,
      };
   }
}
