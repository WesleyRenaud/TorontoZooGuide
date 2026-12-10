import { ConsoleDateFactory } from '../../../datePickers/consoleDateFactory.js';
import { FlatpickrActivationBinder } from '../../../datePickers/flatpickrActivationBinder.js';
import { ItineraryItemFormatter } from '../itineraryItemFormatter.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { ScheduleItemTimeFieldsHelper } from './scheduleItemTimeFieldsHelper.js';

export class ScheduleItemTimeFields {
   static TIME_INPUT_ID = 'itinScheduleItemTime';
   static DURATION_INPUT_ID = 'itinScheduleItemDuration';

   static makeScheduleItemTimeFields(strings = {}) {
      const timeField = ItineraryPanelHelper.el('div', 'schedule-item-field schedule-item-time-field');
      const durationField = ItineraryPanelHelper.el('div', 'schedule-item-field schedule-item-duration-field');
      const timeLabel = ScheduleItemTimeFieldsHelper.createFieldLabel(
         strings.timeLabel ?? '',
         ScheduleItemTimeFields.TIME_INPUT_ID
      );
      const durationLabel = ScheduleItemTimeFieldsHelper.createFieldLabel(
         strings.durationLabel ?? '',
         ScheduleItemTimeFields.DURATION_INPUT_ID
      );
      const timeInput = document.createElement('input');
      const durationInput = document.createElement('input');
      let selectedStartTime = '';
      let areTimesLocked = false;
      let isDurationLocked = false;
      let flatpickrInstance = null;

      timeInput.id = ScheduleItemTimeFields.TIME_INPUT_ID;
      timeInput.className = 'schedule-item-time-input';
      timeInput.type = 'text';
      timeInput.placeholder = strings.timePlaceholder ?? '--:-- --';
      timeInput.autocomplete = 'off';

      durationInput.id = ScheduleItemTimeFields.DURATION_INPUT_ID;
      durationInput.className = 'schedule-item-duration-input';
      durationInput.type = 'number';
      durationInput.min = '1';
      durationInput.step = '1';
      durationInput.placeholder = strings.durationPlaceholder ?? '';

      function clearTimeFieldValues() {
         selectedStartTime = '';
         timeInput.value = '';
         durationInput.value = '';
         flatpickrInstance?.clear();
      }

      function syncFixedTimeFieldPresentation() {
         timeField.classList.toggle('is-disabled', areTimesLocked);
         timeLabel.classList.toggle('is-disabled', areTimesLocked);
      }

      function syncFixedDurationFieldPresentation() {
         durationField.classList.toggle('is-disabled', areTimesLocked || isDurationLocked);
         durationLabel.classList.toggle('is-disabled', areTimesLocked || isDurationLocked);
      }

      function syncTimeInputDisabledState() {
         const disabled = areTimesLocked;

         timeInput.disabled = disabled;
         timeInput.readOnly = disabled;
         timeInput.setAttribute('aria-disabled', String(disabled));
      }

      function syncDurationFieldState() {
         const disabled = areTimesLocked || isDurationLocked;

         durationInput.disabled = disabled;
         durationInput.setAttribute('aria-disabled', String(disabled));
      }

      function commitPickerTime(_selectedDates, dateStr, instance) {
         if (areTimesLocked) {
            return;
         }

         const pickerInstance = instance ?? flatpickrInstance;

         selectedStartTime = ScheduleItemTimeFieldsHelper.readPickerTimeValue(pickerInstance, dateStr, timeInput);
         timeInput.value = selectedStartTime;
      }

      function resolveSelectedStartTime() {
         if (areTimesLocked) {
            return '';
         }

         return selectedStartTime || ScheduleItemTimeFieldsHelper.readPickerTimeValue(flatpickrInstance, '', timeInput);
      }

      timeField.append(timeLabel, timeInput);
      durationField.append(durationLabel, durationInput);
      syncDurationFieldState();
      syncFixedDurationFieldPresentation();

      ConsoleDateFactory.initTimePicker(timeInput, {
         allowInput: false,
         clickOpens: false,
         onChange: commitPickerTime,
         onClose: commitPickerTime,
         onReady(_selectedDates, _dateStr, instance) {
            flatpickrInstance = instance;
            instance.calendarContainer.classList.add('schedule-item-time-picker');
            syncTimeInputDisabledState();
         },
      });
      FlatpickrActivationBinder.install(timeInput, () => flatpickrInstance);

      function setFixedTimeScheduleMode({ lockTimes = false } = {}) {
         areTimesLocked = lockTimes;

         if (lockTimes) {
            isDurationLocked = false;
         }

         clearTimeFieldValues();
         syncTimeInputDisabledState();
         syncDurationFieldState();
         syncFixedTimeFieldPresentation();
         syncFixedDurationFieldPresentation();
      }

      function setFixedDurationScheduleMode({
         lockDuration = false,
         durationMinutes = null,
      } = {}) {
         isDurationLocked = lockDuration;

         if (lockDuration) {
            areTimesLocked = false;
            durationInput.value = durationMinutes != null
               ? String(durationMinutes)
               : '';
         }
         else {
            durationInput.value = '';
         }

         syncTimeInputDisabledState();
         syncDurationFieldState();
         syncFixedTimeFieldPresentation();
         syncFixedDurationFieldPresentation();
      }

      return {
         fields: [timeField, durationField],
         getScheduleTimeOptions() {
            if (areTimesLocked || isDurationLocked) {
               return {
                  startTime: resolveSelectedStartTime(),
                  durationMinutes: null,
               };
            }

            const startTime = resolveSelectedStartTime();
            const durationMinutes = ItineraryItemFormatter.parseDurationMinutes(durationInput.value);

            return {
               startTime,
               durationMinutes,
            };
         },
         reset() {
            setFixedTimeScheduleMode({ lockTimes: false });
            setFixedDurationScheduleMode({ lockDuration: false });
         },
         setFixedDurationScheduleMode,
         setFixedTimeScheduleMode,
      };
   }
}
