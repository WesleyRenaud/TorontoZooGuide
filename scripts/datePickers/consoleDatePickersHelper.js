import { ValueNormalizer } from '../api/valueNormalizer.js';
import { FlatpickrActivationBinder } from './flatpickrActivationBinder.js';
import { FlatpickrAdapter } from './flatpickrAdapter.js';

export class ConsoleDatePickersHelper {
   static DATE_PICKER_OPTIONS = {
      enableTime: false,
      dateFormat: 'Y-m-d',
      clickOpens: false,
      allowInput: false,
   };

   static initDatePicker(inputEl, options = {}, initFlatpickrFn = FlatpickrAdapter.initFlatpickr) {
      const picker = initFlatpickrFn(inputEl, {
         ...ConsoleDatePickersHelper.DATE_PICKER_OPTIONS,
         ...options,
      });

      if (picker) {
         FlatpickrActivationBinder.install(inputEl, () => picker);
      }

      return picker;
   }

   static bindEndDateMinDate(
      startDateEl,
      endDatePicker,
      {
         emptyMinDate = null,
      } = {}
   ) {
      if (!startDateEl || !endDatePicker) {
         return;
      }

      function syncMinDate() {
         const startValue = ValueNormalizer.asTrimmedString(startDateEl.value);

         endDatePicker.set('minDate', startValue || emptyMinDate);
      }

      startDateEl.addEventListener('change', syncMinDate);
      syncMinDate();
   }
}
