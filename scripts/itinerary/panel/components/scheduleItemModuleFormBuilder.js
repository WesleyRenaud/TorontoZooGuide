import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';

export class ScheduleItemModuleFormBuilder {
   static TYPE_SELECT_ID = 'itinScheduleItemType';

   static createFieldLabel(text, inputId) {
      const label = ItineraryPanelHelper.el('label', 'schedule-item-field-label', text);

      label.htmlFor = inputId;
      return label;
   }

   static createOnlyItineraryItemsCheckbox(labelText) {
      const wrap = ItineraryPanelHelper.el('div', 'schedule-item-only-itinerary-wrap');
      const label = ItineraryPanelHelper.el('label', 'schedule-item-only-itinerary-row');
      const checkbox = document.createElement('input');

      checkbox.type = 'checkbox';
      checkbox.className = 'schedule-item-only-itinerary-checkbox';
      checkbox.checked = false;

      const text = ItineraryPanelHelper.el('span', 'schedule-item-only-itinerary-label', labelText);
      label.append(checkbox, text);
      wrap.appendChild(label);

      return { wrap, checkbox };
   }

   static createSelectField({
      label,
      options = [],
      getOptionValue = (option) => option,
      getOptionLabel = (option) => String(option),
   } = {}) {
      const field = ItineraryPanelHelper.el('div', 'schedule-item-field schedule-item-type-field');
      const select = document.createElement('select');
      select.className = 'schedule-item-select';
      select.id = ScheduleItemModuleFormBuilder.TYPE_SELECT_ID;

      field.appendChild(ScheduleItemModuleFormBuilder.createFieldLabel(
         label,
         ScheduleItemModuleFormBuilder.TYPE_SELECT_ID
      ));
      field.appendChild(select);

      options.forEach((option) => {
         const optionEl = document.createElement('option');
         const value = getOptionValue(option);

         optionEl.value = value;
         optionEl.textContent = getOptionLabel(option);
         optionEl.selected = Boolean(option.selected);
         select.appendChild(optionEl);
      });

      return {
         field,
         select,
      };
   }
}
