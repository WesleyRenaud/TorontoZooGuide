import { ItineraryItemFormatter } from '../itineraryItemFormatter.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';

export class ScheduleItemTimeFieldsHelper {
   static createFieldLabel(text, inputId) {
      const label = ItineraryPanelHelper.el('label', 'schedule-item-field-label', text);

      label.htmlFor = inputId;
      return label;
   }

   static readPickerTimeValue(instance, dateStr, inputEl) {
      return ItineraryItemFormatter.formatClockTime(dateStr || instance?.input?.value || inputEl.value || '');
   }
}
