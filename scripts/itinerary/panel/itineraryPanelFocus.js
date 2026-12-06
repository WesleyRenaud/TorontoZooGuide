export class ItineraryPanelFocus {
   static FOCUS_KEY_ATTR = 'data-tzg-panel-focus';
   static PANEL_SELECTOR = '.itinerary-panel';
   static PANEL_HEADING_SELECTOR = '.side-panel-title';
   static SHARED_HEADER_SELECTOR = '.itin-panel-shared-header';
   static VIEW_SELECTOR = '.itin-panel-view';
   static POPUP_SELECTOR = '.tzg-popup';

   static KEY_REBUILD_SCHEDULE = 'action:rebuild-schedule';
   static KEY_UNSCHEDULE_ALL = 'action:unschedule-all';
   static KEY_SCHEDULE_ITEM = 'action:schedule-item';
   static KEY_CLEAR_ITINERARY = 'action:clear-itinerary';
   static KEY_EDIT_ITINERARY = 'action:edit-itinerary';
   static KEY_ITEM_CHANGED = 'action:item-changed';
   static KEY_ARRIVAL_TIME = 'time:arrival';
   static KEY_DEPARTURE_TIME = 'time:departure';
   static REMOVE_KEY_PREFIX = 'remove:';

   static requestedKey = null;

   static assignFocusKey(element, key) {
      if (!element || !key) {
         return;
      }

      element.setAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR, key);
   }

   static removeFocusKey(itemType, itemKey) {
      if (!itemType) {
         return null;
      }

      if (!itemKey) {
         return null;
      }

      return `${ItineraryPanelFocus.REMOVE_KEY_PREFIX}${itemType}:${itemKey}`;
   }

   static request(key) {
      if (!key) {
         return;
      }

      ItineraryPanelFocus.requestedKey = key;
   }

   static clear() {
      ItineraryPanelFocus.requestedKey = null;
   }

   static isLostFocus(element) {
      if (!element) {
         return true;
      }

      if (element === document.body || element === document.documentElement) {
         return true;
      }

      if (document.body && typeof document.body.contains === 'function') {
         return !document.body.contains(element);
      }

      return false;
   }

   static shouldRestoreFocus() {
      const active = document.activeElement;

      if (ItineraryPanelFocus.isLostFocus(active)) {
         return true;
      }

      const panel = document.querySelector(ItineraryPanelFocus.PANEL_SELECTOR);

      if (panel && typeof panel.contains === 'function') {
         if (panel.contains(active)) {
            return true;
         }
      }

      if (typeof active.closest === 'function') {
         const popup = active.closest(ItineraryPanelFocus.POPUP_SELECTOR);

         if (popup) {
            return false;
         }
      }

      return false;
   }

   static findKeyedControl(root, key) {
      if (!root || !key) {
         return null;
      }

      if (typeof root.getAttribute === 'function'
         && root.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR) === key) {
         return root;
      }

      const children = root.children;

      if (!children) {
         return null;
      }

      const childList = Array.from(children);

      for (let index = 0; index < childList.length; index += 1) {
         const match = ItineraryPanelFocus.findKeyedControl(childList[index], key);

         if (match) {
            return match;
         }
      }

      return null;
   }

   static findVisibleKeyedControl(key) {
      const panel = document.querySelector(ItineraryPanelFocus.PANEL_SELECTOR);

      if (!panel || typeof panel.querySelectorAll !== 'function') {
         return null;
      }

      const header = panel.querySelector(ItineraryPanelFocus.SHARED_HEADER_SELECTOR);
      const headerMatch = ItineraryPanelFocus.findKeyedControl(header, key);

      if (headerMatch) {
         return headerMatch;
      }

      const views = Array.from(panel.querySelectorAll(ItineraryPanelFocus.VIEW_SELECTOR));

      for (let index = 0; index < views.length; index += 1) {
         const view = views[index];

         if (view.hidden) {
            continue;
         }

         const match = ItineraryPanelFocus.findKeyedControl(view, key);

         if (match) {
            return match;
         }
      }

      return null;
   }

   static findVisibleRemoveButtons() {
      if (typeof document === 'undefined' || typeof document.querySelector !== 'function') {
         return [];
      }

      const panel = document.querySelector(ItineraryPanelFocus.PANEL_SELECTOR);

      if (!panel || typeof panel.querySelectorAll !== 'function') {
         return [];
      }

      function collect(root, matches) {
         if (typeof root.getAttribute === 'function') {
            const key = root.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR);

            if (key) {
               if (key.startsWith(ItineraryPanelFocus.REMOVE_KEY_PREFIX)) {
                  matches.push(root);
               }
            }
         }

         const children = root.children;

         if (!children) {
            return;
         }

         const childList = Array.from(children);

         for (let index = 0; index < childList.length; index += 1) {
            collect(childList[index], matches);
         }
      }

      const views = Array.from(panel.querySelectorAll(ItineraryPanelFocus.VIEW_SELECTOR));
      const matches = [];

      for (let index = 0; index < views.length; index += 1) {
         const view = views[index];

         if (!view) {
            continue;
         }

         if (view.hidden) {
            continue;
         }

         collect(view, matches);
      }

      return matches;
   }

   static requestRemoveNeighborFocus(itemType, itemKey) {
      const currentKey = ItineraryPanelFocus.removeFocusKey(itemType, itemKey);

      if (!currentKey) {
         ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);
         return;
      }

      const buttons = ItineraryPanelFocus.findVisibleRemoveButtons();
      let currentIndex = -1;

      for (let index = 0; index < buttons.length; index += 1) {
         if (buttons[index].getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR) === currentKey) {
            currentIndex = index;
            break;
         }
      }

      if (currentIndex >= 0 && currentIndex + 1 < buttons.length) {
         ItineraryPanelFocus.request(
            buttons[currentIndex + 1].getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR)
         );
         return;
      }

      if (currentIndex > 0) {
         ItineraryPanelFocus.request(
            buttons[currentIndex - 1].getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR)
         );
         return;
      }

      ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);
   }

   static focusPanelHeading() {
      const panel = document.querySelector(ItineraryPanelFocus.PANEL_SELECTOR);

      if (!panel || typeof panel.querySelector !== 'function') {
         return;
      }

      const heading = panel.querySelector(ItineraryPanelFocus.PANEL_HEADING_SELECTOR);

      if (!heading) {
         return;
      }

      heading.setAttribute('tabindex', '-1');
      heading.focus();
   }

   static restoreAfterPanelRefresh() {
      const key = ItineraryPanelFocus.requestedKey;

      ItineraryPanelFocus.clear();

      if (!key) {
         return;
      }

      if (!ItineraryPanelFocus.shouldRestoreFocus()) {
         return;
      }

      const control = ItineraryPanelFocus.findVisibleKeyedControl(key);

      if (control) {
         control.focus();
         return;
      }

      ItineraryPanelFocus.focusPanelHeading();
   }
}
