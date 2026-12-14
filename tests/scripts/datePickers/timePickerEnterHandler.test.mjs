import assert from 'node:assert/strict';
import test from 'node:test';

import { ReadOpenPickerFormatter } from '../../../scripts/datePickers/readOpenPickerFormatter.js';
import { TimePickerEnterHandler } from '../../../scripts/datePickers/timePickerEnterHandler.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);
const TIME_11_30_AM = ZooClockTimeHelper.displayString(11, 30);
const TIME_11_48_AM = ZooClockTimeHelper.displayString(11, 48);
const TIME_3_00_PM = ZooClockTimeHelper.displayString(15, 0);

installDomTestHooks();


function _createOpenPickerInstance({ hour, minute, amPm }) {
   return {
      isOpen: true,
      calendarContainer: document.createElement('div'),
      config: {
         dateFormat: 'h:i K',
         time_24hr: false,
      },
      selectedDates: [],
      hourElement: { value: hour },
      minuteElement: { value: minute },
      amPM: { textContent: amPm },
      formatDate(date) {
         const hours = date.getHours();
         const minutes = String(date.getMinutes()).padStart(2, '0');
         const displayHour = hours % 12 || 12;

         return `${displayHour}:${minutes} ${hours >= 12 ? 'PM' : 'AM'}`;
      },
   };
}


test('Test_ResolveOpenTimePickerValue_TestInputValue_ExpectPreferInput', () => {
   const original = ReadOpenPickerFormatter.readOpenPickerTime;
   const time = ZooClockTimeHelper.displayString(13, 0);
   ReadOpenPickerFormatter.readOpenPickerTime = () => TIME_3_00_PM;

   using cleanup = deferCleanup(() => {
      ReadOpenPickerFormatter.readOpenPickerTime = original;
   });

   const resolved = TimePickerEnterHandler.resolveOpenTimePickerValue({ value: ` ${time} ` }, {});

   assert.equal(resolved, time);
});


test('Test_ResolveOpenTimePickerValue_TestBlankInput_ExpectPickerTime', () => {
   const original = ReadOpenPickerFormatter.readOpenPickerTime;
   const pickerTime = TIME_3_00_PM;
   ReadOpenPickerFormatter.readOpenPickerTime = () => pickerTime;

   using cleanup = deferCleanup(() => {
      ReadOpenPickerFormatter.readOpenPickerTime = original;
   });

   const resolved = TimePickerEnterHandler.resolveOpenTimePickerValue({ value: '  ' }, {});

   assert.equal(resolved, pickerTime);
});


test('Test_ResolveOpenTimePickerValue_TestNullInput_ExpectPickerTime', () => {
   const original = ReadOpenPickerFormatter.readOpenPickerTime;
   const pickerTime = TIME_3_00_PM;
   ReadOpenPickerFormatter.readOpenPickerTime = () => pickerTime;

   using cleanup = deferCleanup(() => {
      ReadOpenPickerFormatter.readOpenPickerTime = original;
   });

   const resolved = TimePickerEnterHandler.resolveOpenTimePickerValue(null, {});

   assert.equal(resolved, pickerTime);
});


test('Test_ResolvePickerControlsValue_TestTypedMinuteNotInInput_ExpectControlTime', () => {
   const inputEl = { value: TIME_11_48_AM };
   const instance = _createOpenPickerInstance({ hour: '11', minute: '30', amPm: 'AM' });

   const resolved = TimePickerEnterHandler.resolvePickerControlsValue(inputEl, instance);

   assert.equal(resolved, TIME_11_30_AM);
});


test('Test_ResolvePickerControlsValue_TestBlankMinute_ExpectInputValue', () => {
   const time = TIME_11_48_AM;
   const inputEl = { value: time };
   const instance = _createOpenPickerInstance({ hour: '11', minute: '', amPm: 'AM' });

   const resolved = TimePickerEnterHandler.resolvePickerControlsValue(inputEl, instance);

   assert.equal(resolved, time);
});


test('Test_WireTimePickerEnterCommit_TestEnterInPickerControls_ExpectControlTime', () => {
   const commits = [];
   const inputEl = document.createElement('input');
   inputEl.value = TIME_11_48_AM;
   const instance = _createOpenPickerInstance({ hour: '11', minute: '30', amPm: 'AM' });
   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, (nextTime) => {
      commits.push(nextTime);
   });

   instance.calendarContainer.listeners.keydown({
      key: 'Enter',
      preventDefault() {},
      stopImmediatePropagation() {},
   });

   assert.deepEqual(commits, [TIME_11_30_AM]);
});


test('Test_CommitTimeToInput_TestSetDate_ExpectCommitted', () => {
   const time = ZooClockTimeHelper.displayString(14, 0);
   const setDates = [];
   const closes = [];

   TimePickerEnterHandler.commitTimeToInput(time, {
      setDate: (...args) => { setDates.push(args); },
      close: () => { closes.push(true); },
   }, null);

   assert.deepEqual(setDates, [[time, true]]);
   assert.deepEqual(closes, [true]);
});


test('Test_CommitTimeToInput_TestFallback_ExpectInputValue', () => {
   const time = ZooClockTimeHelper.displayString(16, 0);
   const inputEl = { value: '' };

   TimePickerEnterHandler.commitTimeToInput(time, { close: () => {} }, inputEl);

   assert.equal(inputEl.value, time);
});


test('Test_WireTimePickerEnterCommit_TestEnter_ExpectCommit', () => {
   const commits = [];
   const time = TIME_11_00_AM;
   const inputEl = document.createElement('input');
   inputEl.value = time;
   const instance = {
      isOpen: true,
      calendarContainer: document.createElement('div'),
   };

   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, (nextTime) => {
      commits.push(nextTime);
   });
   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, () => {});
   const prevented = [];
   inputEl.listeners.keydown({
      key: 'Enter',
      preventDefault: () => { prevented.push('default'); },
      stopImmediatePropagation: () => { prevented.push('stop'); },
   });

   assert.deepEqual(commits, [time]);
   assert.deepEqual(prevented, ['default', 'stop']);
});


test('Test_WireTimePickerEnterCommit_TestTab_ExpectNoCommit', () => {
   const commits = [];
   const time = TIME_11_00_AM;
   const inputEl = document.createElement('input');
   inputEl.value = time;
   const instance = {
      calendarContainer: document.createElement('div'),
   };
   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, (nextTime) => {
      commits.push(nextTime);
   });

   inputEl.listeners.keydown({ key: 'Tab', preventDefault() {}, stopImmediatePropagation() {} });

   assert.deepEqual(commits, []);
});


test('Test_WireTimePickerEnterCommit_TestMissingArgs_ExpectNoop', () => {
   const wireMissingInput = () => TimePickerEnterHandler.wireTimePickerEnterCommit(null, {}, () => {});
   const wireMissingInstance = () => TimePickerEnterHandler.wireTimePickerEnterCommit({}, null, () => {});
   const wireMissingCommit = () => TimePickerEnterHandler.wireTimePickerEnterCommit({}, {}, null);

   assert.doesNotThrow(wireMissingInput);
   assert.doesNotThrow(wireMissingInstance);
   assert.doesNotThrow(wireMissingCommit);
});


test('Test_WireTimePickerEnterCommit_TestEnterEmpty_ExpectNoCommit', () => {
   const original = ReadOpenPickerFormatter.readOpenPickerTime;
   ReadOpenPickerFormatter.readOpenPickerTime = () => '';
   const commits = [];
   const inputEl = document.createElement('input');
   inputEl.value = '';
   const instance = {
      isOpen: true,
      calendarContainer: document.createElement('div'),
   };

   using cleanup = deferCleanup(() => {
      ReadOpenPickerFormatter.readOpenPickerTime = original;
   });

   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, (time) => {
      commits.push(time);
   });
   inputEl.listeners.keydown({
      key: 'Enter',
      preventDefault() {},
      stopImmediatePropagation() {},
   });

   assert.deepEqual(commits, []);
   assert.equal(commits.length, Position.FIRST);
});


test('Test_WireTimePickerEnterCommit_TestEnterWhenClosed_ExpectNoCommit', () => {
   const commits = [];
   const time = TIME_11_00_AM;
   const inputEl = document.createElement('input');
   inputEl.value = time;
   const instance = {
      isOpen: false,
      calendarContainer: document.createElement('div'),
   };
   const prevented = [];

   TimePickerEnterHandler.wireTimePickerEnterCommit(inputEl, instance, (nextTime) => {
      commits.push(nextTime);
   });
   inputEl.listeners.keydown({
      key: 'Enter',
      preventDefault: () => { prevented.push('default'); },
      stopImmediatePropagation: () => { prevented.push('stop'); },
   });

   assert.deepEqual(commits, []);
   assert.deepEqual(prevented, []);
});

