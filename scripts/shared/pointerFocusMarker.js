export class PointerFocusMarker {
   static POINTER_OPENED_ATTRIBUTE = 'data-pointer-opened';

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
}
