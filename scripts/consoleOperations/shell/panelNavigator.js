import { PanelNavigatorUrlHelper } from './panelNavigatorUrlHelper.js';
export class PanelNavigator {
   static ACTIVE_CONSOLE_PANEL_QUERY_PARAM = 'panel';
   static PANEL_HEADING_SELECTOR = '.console-operations-panel-title';
   static MENU_SELECTOR = '.console-operations-menu';
   static MENU_BUTTON_SELECTOR = '.console-operations-menu-btn';

   static isConsoleMenuButtonFocused(doc, panelEl) {
      if (!panelEl) {
         return false;
      }

      return Array.from(doc.querySelectorAll(PanelNavigator.MENU_BUTTON_SELECTOR))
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

   static setConsoleMenuTabStop(doc, tabStopButton) {
      doc
         .querySelectorAll(PanelNavigator.MENU_BUTTON_SELECTOR)
         .forEach(button => {
            if (button === tabStopButton) {
               button.setAttribute('tabindex', '0');
               return;
            }

            button.setAttribute('tabindex', '-1');
         });
   }

   static getConsoleMenuTargetIndex(key, currentIndex, buttonCount) {
      if (key === 'ArrowDown') {
         return (currentIndex + 1) % buttonCount;
      }

      if (key === 'ArrowUp') {
         return (currentIndex - 1 + buttonCount) % buttonCount;
      }

      if (key === 'Home') {
         return 0;
      }

      if (key === 'End') {
         return buttonCount - 1;
      }

      return -1;
   }

   static handleConsoleMenuKeydown(doc, event) {
      const buttons = Array.from(doc.querySelectorAll(PanelNavigator.MENU_BUTTON_SELECTOR));
      const currentIndex = buttons.indexOf(event.target);

      if (currentIndex === -1) {
         return;
      }

      const targetIndex = PanelNavigator.getConsoleMenuTargetIndex(
         event.key,
         currentIndex,
         buttons.length
      );

      if (targetIndex === -1) {
         return;
      }

      event.preventDefault();

      const targetButton = buttons[targetIndex];
      PanelNavigator.setConsoleMenuTabStop(doc, targetButton);
      targetButton.focus();
   }

   static bindConsoleMenuKeyboardNavigation(doc) {
      const menuEl = doc.querySelector(PanelNavigator.MENU_SELECTOR);

      if (!menuEl) {
         return;
      }

      menuEl.addEventListener('keydown', event => {
         PanelNavigator.handleConsoleMenuKeydown(doc, event);
      });
   }

   static clearConsoleMenuButtonSelection(doc = document) {
      doc
         .querySelectorAll(PanelNavigator.MENU_BUTTON_SELECTOR)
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
      PanelNavigator.bindConsoleMenuKeyboardNavigation(doc);

      function activatePanel(panelEl) {
         const openedFromMenuButton = PanelNavigator.isConsoleMenuButtonFocused(doc, panelEl);

         doc
            .querySelectorAll('.console-operations-panel')
            .forEach(panel => panel.classList.remove('active'));

         panelEl?.classList.add('active');
         PanelNavigatorUrlHelper.updateConsolePanelUrl(panelEl?.id, urlOptions);

         doc
            .querySelectorAll(PanelNavigator.MENU_BUTTON_SELECTOR)
            .forEach(button => {
               const isActive = button.dataset.panelTarget === panelEl?.id;

               button.classList.toggle('active', isActive);

               if (isActive) {
                  PanelNavigator.setConsoleMenuTabStop(doc, button);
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
