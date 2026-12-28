export class CheckboxEnterToggle {
   static ENTER_KEY = 'Enter';
   static CHECKBOX_TYPE = 'checkbox';
   static KEYDOWN_EVENT = 'keydown';
   static boundDocuments = new WeakSet();

   static bind(doc = globalThis.document) {
      if (!doc?.addEventListener) {
         return;
      }

      if (CheckboxEnterToggle.boundDocuments.has(doc)) {
         return;
      }

      CheckboxEnterToggle.boundDocuments.add(doc);
      doc.addEventListener(CheckboxEnterToggle.KEYDOWN_EVENT, (event) => {
         CheckboxEnterToggle.handleKeydown(event);
      });
   }

   static handleKeydown(event) {
      if (!CheckboxEnterToggle.shouldToggle(event)) {
         return;
      }

      event.preventDefault();
      event.target.click();
   }

   static shouldToggle(event) {
      if (event.key !== CheckboxEnterToggle.ENTER_KEY) {
         return false;
      }

      if (event.repeat || event.defaultPrevented) {
         return false;
      }

      if (CheckboxEnterToggle.hasModifierKey(event)) {
         return false;
      }

      return CheckboxEnterToggle.isEnabledCheckbox(event.target);
   }

   static hasModifierKey(event) {
      return Boolean(event.altKey || event.ctrlKey || event.metaKey || event.shiftKey);
   }

   static isEnabledCheckbox(target) {
      return target?.type === CheckboxEnterToggle.CHECKBOX_TYPE && !target.disabled;
   }
}
