import { ValueNormalizer } from '../api/valueNormalizer.js';

export class OverlayBackgroundInert {
   static NON_CONTENT_TAGS = new Set(['script', 'style', 'link', 'template', 'noscript']);
   static RELATED_POPUP_SELECTOR = '.flatpickr-calendar';
   static INERT_ATTRIBUTE = 'inert';

   constructor() {
      this.inertedElements = [];
   }

   static isRelatedPopup(element) {
      if (!element) {
         return false;
      }

      if (typeof element.closest !== 'function') {
         return false;
      }

      return Boolean(element.closest(OverlayBackgroundInert.RELATED_POPUP_SELECTOR));
   }

   static shouldSkipBackgroundElement(element, overlayNode) {
      if (!element) {
         return true;
      }

      if (element === overlayNode) {
         return true;
      }

      const tagName = ValueNormalizer.asString(element.tagName).toLowerCase();

      return OverlayBackgroundInert.NON_CONTENT_TAGS.has(tagName)
         || element.hasAttribute(OverlayBackgroundInert.INERT_ATTRIBUTE)
         || OverlayBackgroundInert.isRelatedPopup(element);
   }

   markBackgroundInert(overlay) {
      const doc = globalThis.document;

      if (!doc) {
         return;
      }

      const body = doc.body;
      let node = overlay;

      while (node && node !== body && node.parentElement) {
         const parent = node.parentElement;

         for (const sibling of parent.children) {
            if (OverlayBackgroundInert.shouldSkipBackgroundElement(sibling, node)) {
               continue;
            }

            sibling.setAttribute(OverlayBackgroundInert.INERT_ATTRIBUTE, '');
            this.inertedElements.push(sibling);
         }

         node = parent;
      }
   }

   restoreBackground() {
      this.inertedElements.forEach((element) => {
         element.removeAttribute(OverlayBackgroundInert.INERT_ATTRIBUTE);
      });
      this.inertedElements = [];
   }
}
