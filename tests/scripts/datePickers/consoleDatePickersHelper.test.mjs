import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleDatePickersHelper } from '../../../scripts/datePickers/consoleDatePickersHelper.js';
import { FlatpickrActivationBinder } from '../../../scripts/datePickers/flatpickrActivationBinder.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

installDomTestHooks();


function _createPickerInstance() {
   const calendar = document.createElement('div');

   return {
      isOpen: false,
      openCalls: 0,
      calendarContainer: calendar,
      config: {},
      open() {
         this.isOpen = true;
         this.openCalls += 1;
      },
   };
}


test('Test_InitDatePicker_TestOptions_ExpectMerged', () => {
   const calls = [];
   const inputEl = document.createElement('input');

   ConsoleDatePickersHelper.initDatePicker(inputEl, { allowInput: true }, (el, options) => {
      calls.push({ el, options });
      return { id: 'picker' };
   });

   assert.equal(calls.length, Position.SECOND);
   assert.equal(calls.at(Position.FIRST).el, inputEl);
   assert.deepEqual(calls.at(Position.FIRST).options, {
      ...ConsoleDatePickersHelper.DATE_PICKER_OPTIONS,
      allowInput: true,
   });
});


test('Test_BindEndDateMinDate_TestMissingStart_ExpectNoOp', () => {
   const endDatePicker = { set() {} };

   const bind = () => ConsoleDatePickersHelper.bindEndDateMinDate(null, endDatePicker);

   assert.doesNotThrow(bind);
});


test('Test_BindEndDateMinDate_TestMissingPicker_ExpectNoOp', () => {
   const startDateEl = document.createElement('input');

   const bind = () => ConsoleDatePickersHelper.bindEndDateMinDate(startDateEl, null);

   assert.doesNotThrow(bind);
});


test('Test_BindEndDateMinDate_TestChange_ExpectMinDateSynced', () => {
   const startDateEl = document.createElement('input');
   const date = DATE_2026_06_15;
   const emptyMinDate = 'today';
   const sets = [];
   const endDatePicker = {
      set(key, value) {
         sets.push({ key, value });
      },
   };
   startDateEl.value = date;

   ConsoleDatePickersHelper.bindEndDateMinDate(startDateEl, endDatePicker, {
      emptyMinDate,
   });

   assert.deepEqual(sets, [{ key: 'minDate', value: date }]);
});


test('Test_BindEndDateMinDate_TestBlankChange_ExpectEmptyMinDate', () => {
   const startDateEl = document.createElement('input');
   const date = DATE_2026_06_15;
   const emptyMinDate = 'today';
   const sets = [];
   const endDatePicker = {
      set(key, value) {
         sets.push({ key, value });
      },
   };
   startDateEl.value = date;
   ConsoleDatePickersHelper.bindEndDateMinDate(startDateEl, endDatePicker, {
      emptyMinDate,
   });
   startDateEl.value = '   ';

   startDateEl.listeners.change();

   assert.deepEqual(sets.at(Position.SECOND), { key: 'minDate', value: emptyMinDate });
});


test('Test_InitDatePicker_TestDefaults_ExpectCalendarOnlyOptions', () => {
   const inputEl = document.createElement('input');
   let passedOptions = null;

   ConsoleDatePickersHelper.initDatePicker(inputEl, {}, (el, options) => {
      passedOptions = options;
      return _createPickerInstance();
   });

   assert.equal(passedOptions.clickOpens, false);
   assert.equal(passedOptions.allowInput, false);
});


test('Test_InitDatePicker_TestPickerCreated_ExpectComboboxAttributes', () => {
   const inputEl = document.createElement('input');
   const picker = _createPickerInstance();

   const result = ConsoleDatePickersHelper.initDatePicker(inputEl, {}, () => picker);

   assert.equal(result, picker);
   assert.equal(inputEl.getAttribute('role'), FlatpickrActivationBinder.INPUT_ROLE);
   assert.equal(
      inputEl.getAttribute('aria-haspopup'),
      FlatpickrActivationBinder.HAS_POPUP_VALUE
   );
   assert.equal(
      inputEl.getAttribute('aria-expanded'),
      FlatpickrActivationBinder.EXPANDED_FALSE
   );
   assert.equal(inputEl.getAttribute('aria-controls'), picker.calendarContainer.id);
});


test('Test_InitDatePicker_TestMouseDown_ExpectPickerOpened', () => {
   const inputEl = document.createElement('input');
   const picker = _createPickerInstance();
   ConsoleDatePickersHelper.initDatePicker(inputEl, {}, () => picker);

   inputEl.listeners.mousedown({ button: 0 });

   assert.equal(picker.isOpen, true);
   assert.equal(picker.openCalls, Position.SECOND);
   assert.equal(
      inputEl.getAttribute('aria-expanded'),
      FlatpickrActivationBinder.EXPANDED_TRUE
   );
});


test('Test_InitDatePicker_TestNoPicker_ExpectNoAttributes', () => {
   const inputEl = document.createElement('input');

   const result = ConsoleDatePickersHelper.initDatePicker(inputEl, {}, () => null);

   assert.equal(result, null);
   assert.equal(inputEl.getAttribute('role'), null);
});
