import { ConsoleDateFactory } from '../../../datePickers/consoleDateFactory.js';
import { FlatpickrActivationBinder } from '../../../datePickers/flatpickrActivationBinder.js';
import { ItineraryItemFormatter } from '../itineraryItemFormatter.js';
import { ItineraryPanelFocus } from '../itineraryPanelFocus.js';
import { ItineraryPanelHelper } from '../itineraryPanelHelper.js';
import { ItineraryTimeInputHelper } from './itineraryTimeInputHelper.js';
import { Strings } from '../../../strings.js';
import { ValidationBubbleFragment } from '../../../validationBubbleFragment.js';

export class ItineraryTimeView {
   static makeItineraryTimeInput({
      label,
      value = '',
      onChange = null,
      clearAriaLabel = '',
      timePickerOptions = {},
      validateTime = null,
      resolveInvalidMessage = null,
      invalidMessage = '',
      focusKey = '',
   }) {
      const field = ItineraryPanelHelper.el('label', 'itinerary-day-time-control');
      const labelText = ItineraryPanelHelper.el('span', 'itinerary-day-time-control-label', label);
      const form = ItineraryPanelHelper.el('form', 'itinerary-day-time-form');
      const inputWrap = ItineraryPanelHelper.el('div', 'itinerary-day-time-input-wrap');
      const input = ItineraryPanelHelper.el('input', 'itinerary-day-time-input');
      const validationBubble = ValidationBubbleFragment.createValidationBubbleController({
         anchorEl: inputWrap,
      });
      let committedValue = value ? ItineraryItemFormatter.formatClockTime(value) : '';
      let flatpickrInstance = null;
      let latestPickerValue = committedValue;
      let suppressNextCloseSave = false;
      let outsidePointerDownHandler = null;
      const clearButton = document.createElement('button');

      clearButton.type = 'button';
      clearButton.className = 'itinerary-day-time-clear-btn';
      clearButton.setAttribute('aria-label', clearAriaLabel);
      clearButton.textContent = Strings.common.closeSymbol;
      clearButton.hidden = !onChange;
      ItineraryPanelFocus.assignFocusKey(input, focusKey);

      function syncClearButtonState() {
         if (!onChange) {
            clearButton.hidden = true;
            clearButton.disabled = true;
            return;
         }

         clearButton.hidden = false;
         clearButton.disabled = !committedValue;
      }

      function syncPickerToCommittedValue() {
         if (flatpickrInstance) {
            if (committedValue) {
               flatpickrInstance.setDate(committedValue, false);
            }
            else {
               // Time-only flatpickr clear() resets the hour spinner to defaultHour
               // (noon). A following blur/updateTime can then write "12:00 PM" into
               // the input even though nothing is selected.
               flatpickrInstance.clear(false);
            }
         }

         input.value = committedValue;
         syncClearButtonState();
      }

      function restoreCommittedTimeDisplay(afterRestore = null) {
         latestPickerValue = committedValue;
         syncPickerToCommittedValue();
         // Flatpickr runs updateTime on blur after onClose; with an empty
         // selection that writes defaultHour (12:00 PM) into the input. Wait
         // two frames so that write lands, then restore the committed display.
         requestAnimationFrame(() => {
            requestAnimationFrame(() => {
               syncPickerToCommittedValue();
               afterRestore?.();
            });
         });
      }

      function rejectInvalidTime(nextValue) {
         const message = resolveInvalidMessage?.(nextValue) ?? invalidMessage;
         restoreCommittedTimeDisplay(() => {
            validationBubble.show(message);
         });
      }

      async function saveSelectedTime(_selectedDates, dateStr, instance) {
         if (instance) {
            flatpickrInstance = instance;
         }

         const nextValue = ItineraryTimeInputHelper.readPickerTimeValue(instance, dateStr, input)
            || latestPickerValue;

         if (nextValue === committedValue) {
            validationBubble.dismiss();
            return;
         }

         if (validateTime && !validateTime(nextValue)) {
            rejectInvalidTime(nextValue);
            return;
         }

         try {
            input.disabled = true;
            validationBubble.dismiss();
            await onChange?.(nextValue || null);
            committedValue = nextValue;
            latestPickerValue = nextValue;
            syncClearButtonState();
         }
         catch (error) {
            if (error?.name === 'ItineraryTimeChangeCancelledError') {
               restoreCommittedTimeDisplay();
               return;
            }

            console.error(Strings.itinerary.errors.failedToUpdateTime, error);
            rejectInvalidTime(nextValue);
         }
         finally {
            input.disabled = !onChange;
         }
      }

      async function clearCommittedTime() {
         if (!committedValue || !onChange) {
            return;
         }

         input.disabled = true;
         validationBubble.dismiss();
         await onChange('');
         committedValue = '';
         latestPickerValue = '';
         syncPickerToCommittedValue();
         syncClearButtonState();
         input.disabled = !onChange;
      }

      function isPickerTarget(target) {
         return (
            field.contains?.(target)
            || flatpickrInstance?.calendarContainer?.contains?.(target)
         );
      }

      function commitPickerValueAfterOutsideClick() {
         requestAnimationFrame(() => {
            if (flatpickrInstance?.isOpen) {
               suppressNextCloseSave = true;
               flatpickrInstance.close();
            }

            saveSelectedTime(null, '', flatpickrInstance);
         });
      }

      function unbindOutsidePointerDown() {
         if (!outsidePointerDownHandler) {
            return;
         }

         document.removeEventListener(
            'mousedown',
            outsidePointerDownHandler,
            true
         );
         outsidePointerDownHandler = null;
      }

      function bindOutsidePointerDown() {
         unbindOutsidePointerDown();
         outsidePointerDownHandler = (event) => {
            if (isPickerTarget(event.target)) {
               return;
            }

            commitPickerValueAfterOutsideClick();
         };

         document.addEventListener('mousedown', outsidePointerDownHandler, true);
      }

      function handlePickerClose(selectedDates, dateStr, instance) {
         unbindOutsidePointerDown();

         if (suppressNextCloseSave) {
            suppressNextCloseSave = false;
            return;
         }

         saveSelectedTime(selectedDates, dateStr, instance);
      }

      input.type = 'text';
      input.setAttribute('aria-label', label);
      input.value = committedValue;
      input.placeholder = '--:-- --';
      input.disabled = !onChange;
      form.noValidate = true;
      form.addEventListener('submit', (event) => {
         event.preventDefault();
      });
      field.append(labelText, form);
      form.appendChild(inputWrap);
      clearButton.addEventListener('click', (event) => {
         event.preventDefault();
         event.stopPropagation();
         clearCommittedTime();
      });
      inputWrap.appendChild(input);
      inputWrap.appendChild(clearButton);
      syncClearButtonState();
      flatpickrInstance = ConsoleDateFactory.initTimePicker(input, {
         allowInput: false,
         onChange(_selectedDates, dateStr, instance) {
            latestPickerValue = ItineraryTimeInputHelper.readPickerTimeValue(instance, dateStr, input);
         },
         onOpen: () => {
            validationBubble.dismiss();
            bindOutsidePointerDown();
         },
         onClose: handlePickerClose,
         onReady(_selectedDates, _dateStr, instance) {
            flatpickrInstance = instance;
            instance.calendarContainer.classList.add('itinerary-day-time-picker');
         },
         ...timePickerOptions,
         clickOpens: false,
      });
      FlatpickrActivationBinder.install(input, () => flatpickrInstance);

      return field;
   }
}
