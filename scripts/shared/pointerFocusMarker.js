import { CheckboxEnterToggle } from './checkboxEnterToggle.js';

export class PointerFocusMarker {
   static POINTER_OPENED_ATTRIBUTE = 'data-pointer-opened';

   static NON_TEXT_INPUT_TYPES = new Set([
      'button',
      'checkbox',
      'color',
      'file',
      'hidden',
      'image',
      'radio',
      'range',
      'reset',
      'submit',
   ]);

   static pointerFocusedTextInput = null;

   static bind(element) {
      if (!element) {
         return;
      }

      element.addEventListener('pointerdown', () => {
         element.setAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE, '');
      });
      element.addEventListener('blur', () => {
         element.removeAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE);
      });
      element.addEventListener('keydown', () => {
         element.removeAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE);
      });
   }

   static bindTextInputs(doc = globalThis.document) {
      CheckboxEnterToggle.bind(doc);

      if (!doc?.addEventListener) {
         return;
      }

      doc.addEventListener('pointerdown', (event) => {
         PointerFocusMarker.markPointerTextInput(event);
      }, true);
      doc.addEventListener('focusin', (event) => {
         PointerFocusMarker.syncTextInputFocus(event);
      }, true);
      doc.addEventListener('focusout', (event) => {
         PointerFocusMarker.clearTextInputPointerMark(event);
      }, true);
   }

   static isTextInput(element) {
      const tagName = String(element?.tagName ?? '').toUpperCase();

      if (tagName === 'TEXTAREA') {
         return true;
      }

      if (tagName !== 'INPUT') {
         return false;
      }

      const type = String(element.getAttribute?.('type') ?? element.type ?? '').toLowerCase();
      return !PointerFocusMarker.NON_TEXT_INPUT_TYPES.has(type);
   }

   static textInputFromTarget(target) {
      const label = target?.closest?.('label');
      const candidate = label?.control ?? target;

      return PointerFocusMarker.isTextInput(candidate) ? candidate : null;
   }

   static markPointerTextInput(event) {
      const input = PointerFocusMarker.textInputFromTarget(event.target);

      if (!input) {
         return;
      }

      PointerFocusMarker.pointerFocusedTextInput = input;
      input.setAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE, '');
   }

   static syncTextInputFocus(event) {
      const input = event.target;
      const pointerInput = PointerFocusMarker.pointerFocusedTextInput;

      PointerFocusMarker.pointerFocusedTextInput = null;

      if (!PointerFocusMarker.isTextInput(input)) {
         return;
      }

      if (input === pointerInput) {
         input.setAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE, '');
         return;
      }

      input.removeAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE);
   }

   static clearTextInputPointerMark(event) {
      const input = event.target;

      if (!PointerFocusMarker.isTextInput(input)) {
         return;
      }

      input.removeAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE);

      if (PointerFocusMarker.pointerFocusedTextInput === input) {
         PointerFocusMarker.pointerFocusedTextInput = null;
      }
   }
}
