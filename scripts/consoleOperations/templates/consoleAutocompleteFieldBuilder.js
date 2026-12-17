import { ConsoleFieldPrimitiveBuilder } from './consoleFieldPrimitiveBuilder.js';

export class ConsoleAutocompleteFieldBuilder {
   static createAutocompleteField({
      label,
      inputId,
      resultsId,
      placeholder,
   } = {}) {
      const fieldEl = ConsoleFieldPrimitiveBuilder.createFieldWrapper();
      const labelEl = ConsoleFieldPrimitiveBuilder.createLabel({
         text: label,
         htmlFor: inputId,
      });

      const inputEl = ConsoleFieldPrimitiveBuilder.createInput({
         inputId,
         className: 'console-operations-input',
         placeholder,
         autocomplete: 'off',
      });

      inputEl.setAttribute('role', 'combobox');
      inputEl.setAttribute('aria-autocomplete', 'list');
      inputEl.setAttribute('aria-expanded', 'false');
      inputEl.setAttribute('aria-controls', resultsId);

      const resultsEl = document.createElement('div');
      resultsEl.id = resultsId;
      resultsEl.setAttribute('role', 'listbox');
      resultsEl.tabIndex = -1;
      resultsEl.className = 'console-operations-autocomplete';

      fieldEl.append(labelEl, inputEl, resultsEl);
      return fieldEl;
   }
}
