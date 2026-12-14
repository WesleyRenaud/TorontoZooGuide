import assert from 'node:assert/strict';
import test from 'node:test';

import { FlatpickrActivationBinder } from '../../../../scripts/datePickers/flatpickrActivationBinder.js';
import { DateSelectorPickerBinder } from '../../../../scripts/itinerary/selectors/dateSelectorPickerBinder.js';
import { VisitDateFormatter } from '../../../../scripts/visitDates/visitDateFormatter.js';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { makeNoonDate } from '../../helpers/visitDateMock.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const DATE_2026_06_16 = VisitDateValidator.isoDateString(2026, 6, 16);
const floor = makeNoonDate(2026, 5, 15);
const maxDate = makeNoonDate(2026, 5, 17);


test('Test_CreateDatePickerBinding_TestCallbacks_ExpectModelWired', () => {
   const inputEl = createDomNode('input', 'itin-date-input');
   const syncedDates = [];
   let currentDate = floor;
   let syncedMaxDate = null;
   const flatpickrCalls = [];
   const selectedDate = makeNoonDate(2026, 5, 16);
   let capturedOptions = null;

   const binding = DateSelectorPickerBinder.createDatePickerBinding({
      inputEl,
      getDate: () => currentDate,
      setDate: (date, { updateInput = true } = {}) => {
         currentDate = date;

         if (updateInput) {
            syncedDates.push(date);
         }

         return true;
      },
      syncInputValue: (date) => {
         syncedDates.push(date);
      },
      earliestDateFloor: floor,
      getTodayFn: () => floor,
      getMaxDateFn: () => maxDate,
      daysAhead: 2,
      initFlatpickr: (_input, options) => {
         capturedOptions = options;
         const instance = {
            input: _input,
            close() {
               flatpickrCalls.push('close');
            },
            set(property, value) {
               if (property === 'maxDate') {
                  syncedMaxDate = value;
               }

               flatpickrCalls.push(`${property}:${value}`);
            },
            setDate() {},
         };

         options.onReady(floor, DATE_2026_06_15, instance);
         options.onChange(selectedDate, DATE_2026_06_16, instance);
         options.onClose();

         return instance;
      },
   });

   binding.init();
   binding.syncBounds();
   binding.close();

   assert.equal(capturedOptions.clickOpens, false);
   assert.equal(inputEl.getAttribute('aria-haspopup'), 'dialog');
   assert.equal(inputEl.getAttribute('aria-expanded'), 'false');
   assert.equal(currentDate, selectedDate);
   assert.match(inputEl.value, new RegExp(VisitDateFormatter.displayMonthDayYear(2026, 6, 16)));
   assert.equal(syncedDates.length, 3);
   assert.equal(syncedMaxDate, maxDate);
   assert.ok(flatpickrCalls.includes('close'));
});


test('Test_CreateDatePickerBinding_TestPointerChange_ExpectBlur', () => {
   const inputEl = createDomNode('input', 'itin-date-input');
   let blurred = false;
   inputEl.blur = () => {
      blurred = true;
   };
   inputEl[FlatpickrActivationBinder.POINTER_OPENED_PROPERTY] = true;
   const selectedDate = makeNoonDate(2026, 5, 16);

   const binding = DateSelectorPickerBinder.createDatePickerBinding({
      inputEl,
      getDate: () => floor,
      setDate: () => true,
      syncInputValue: () => {},
      earliestDateFloor: floor,
      getTodayFn: () => floor,
      getMaxDateFn: () => maxDate,
      daysAhead: 2,
      initFlatpickr: (_input, options) => {
         const instance = {
            input: _input,
            close() {},
            set() {},
            setDate() {},
         };
         options.onChange(selectedDate, DATE_2026_06_16, instance);
         return instance;
      },
   });

   binding.init();

   assert.equal(blurred, true);
});


test('Test_SyncBounds_TestNullDate_ExpectNoFlatpickrUpdate', () => {
   const inputEl = createDomNode('input', 'itin-date-input');
   let currentDate = floor;
   const flatpickrCalls = [];
   const binding = DateSelectorPickerBinder.createDatePickerBinding({
      inputEl,
      getDate: () => currentDate,
      setDate: (date) => {
         currentDate = date;
         return true;
      },
      syncInputValue: () => {},
      earliestDateFloor: floor,
      getTodayFn: () => floor,
      getMaxDateFn: () => maxDate,
      daysAhead: 2,
      initFlatpickr: (_input, options) => {
         const instance = {
            input: _input,
            close() {},
            set(property, value) {
               flatpickrCalls.push(`${property}:${value}`);
            },
            setDate() {},
         };

         options.onReady(floor, DATE_2026_06_15, instance);
         return instance;
      },
   });
   binding.init();
   currentDate = null;
   const beforeNullSync = flatpickrCalls.length;

   binding.syncBounds();

   assert.equal(flatpickrCalls.length, beforeNullSync);
});
