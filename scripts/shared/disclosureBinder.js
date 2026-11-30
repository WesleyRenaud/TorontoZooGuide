export class DisclosureBinder {
   static EXPANDED_TRUE = 'true';
   static EXPANDED_FALSE = 'false';
   static ESCAPE_KEY = 'Escape';

   static syncExpanded(button, isOpen) {
      if (isOpen) {
         button.setAttribute('aria-expanded', DisclosureBinder.EXPANDED_TRUE);
         return;
      }

      button.setAttribute('aria-expanded', DisclosureBinder.EXPANDED_FALSE);
   }

   static connectControls(button, panel) {
      if (!panel.id) {
         return;
      }

      button.setAttribute('aria-controls', panel.id);
   }

   static isEscapeKey(event) {
      return event.key === DisclosureBinder.ESCAPE_KEY;
   }

   static isFocusWithin(container) {
      const active = globalThis.document.activeElement;

      if (!active) {
         return false;
      }

      return container.contains(active);
   }

   static isFocusLost() {
      const doc = globalThis.document;
      const active = doc.activeElement;

      if (!active) {
         return true;
      }

      if (active === doc.body) {
         return true;
      }

      if (active === doc.documentElement) {
         return true;
      }

      return false;
   }

   static shouldHandleEscape(event, container) {
      if (!DisclosureBinder.isEscapeKey(event)) {
         return false;
      }

      if (event.defaultPrevented) {
         return false;
      }

      if (DisclosureBinder.isFocusWithin(container)) {
         return true;
      }

      return DisclosureBinder.isFocusLost();
   }

   static restoreFocus(button) {
      button.focus();
   }
}
