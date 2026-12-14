import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ScheduleItemTimeFields } from '../../../../../scripts/itinerary/panel/components/scheduleItemTimeFields.js';
import { ConsoleDateFactory } from '../../../../../scripts/datePickers/consoleDateFactory.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const SCHEDULE_TIME = 'Schedule time';
const TIME_12_00_PM = ZooClockTimeHelper.displayString(12, 0);
const TIME_1_15_PM = ZooClockTimeHelper.displayString(13, 15);

function _getTimeInput(fields) {
   const timeField = fields.fields[Position.FIRST];

   return timeField.children.find((child) => (
      child.className?.includes('schedule-item-time-input')
   ));
}

function _getDurationInput(fields) {
   const durationField = fields.fields[Position.SECOND];

   return durationField.children.find((child) => (
      child.className?.includes('schedule-item-duration-input')
   ));
}

function _getTimeField(fields) {
   return fields.fields[Position.FIRST];
}

function _getDurationField(fields) {
   return fields.fields[Position.SECOND];
}

installDomTestHooks({
   after: () => {
      delete globalThis.fetch;
   },
});


test('Test_MakeScheduleItemTimeFields_TestLabels_ExpectFieldNames', () => {
   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const timeInput = _getTimeInput(fields);
   const durationInput = _getDurationInput(fields);
   const timeLabel = _getTimeField(fields).children.at(Position.FIRST);
   const durationLabel = _getDurationField(fields).children.at(Position.FIRST);

   assert.equal(timeInput.id, ScheduleItemTimeFields.TIME_INPUT_ID);
   assert.equal(timeLabel.htmlFor, timeInput.id);
   assert.equal(durationInput.id, ScheduleItemTimeFields.DURATION_INPUT_ID);
   assert.equal(durationLabel.htmlFor, durationInput.id);
});


test('Test_MakeScheduleItemTimeFields_TestSubmit_ExpectInputValue', () => {
   const startTime = TIME_12_00_PM;

   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const timeInput = _getTimeInput(fields);
   timeInput.value = startTime;
   const options = fields.getScheduleTimeOptions();

   assert.deepEqual(options, {
      startTime,
      durationMinutes: null,
   });
});


test('Test_MakeScheduleItemTimeFields_TestFixedTime_ExpectDisabledEmpty', () => {
   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const timeInput = _getTimeInput(fields);
   const durationInput = _getDurationInput(fields);
   const timeField = _getTimeField(fields);
   const durationField = _getDurationField(fields);
   timeInput.value = TIME_12_00_PM;
   durationInput.value = '30';

   fields.setFixedTimeScheduleMode({ lockTimes: true });
   const options = fields.getScheduleTimeOptions();

   assert.equal(timeInput.disabled, true);
   assert.equal(timeInput.value, '');
   assert.equal(durationInput.disabled, true);
   assert.equal(durationInput.value, '');
   assert.equal(timeField.classList.contains('is-disabled'), true);
   assert.equal(durationField.classList.contains('is-disabled'), true);
   assert.deepEqual(options, {
      startTime: '',
      durationMinutes: null,
   });
});


test('Test_MakeScheduleItemTimeFields_TestClearFixedTime_ExpectEnabled', () => {
   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const timeInput = _getTimeInput(fields);
   const durationInput = _getDurationInput(fields);
   const timeField = _getTimeField(fields);
   const durationField = _getDurationField(fields);

   fields.setFixedTimeScheduleMode({ lockTimes: true });
   fields.reset();

   assert.equal(timeInput.disabled, false);
   assert.equal(timeInput.value, '');
   assert.equal(durationInput.disabled, false);
   assert.equal(durationInput.value, '');
   assert.equal(timeField.classList.contains('is-disabled'), false);
   assert.equal(durationField.classList.contains('is-disabled'), false);
});


test('Test_MakeScheduleItemTimeFields_TestDurationOnly_ExpectAllowed', () => {
   const durationValue = '25';

   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const durationInput = _getDurationInput(fields);
   durationInput.value = durationValue;
   const options = fields.getScheduleTimeOptions();

   assert.equal(durationInput.disabled, false);
   assert.deepEqual(options, {
      startTime: '',
      durationMinutes: Number(durationValue),
   });
});


test('Test_MakeScheduleItemTimeFields_TestFixedDuration_ExpectEditableStart', () => {
   const startTime = ZooClockTimeHelper.displayString(10, 0);
   const durationMinutes = 75;

   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   const timeInput = _getTimeInput(fields);
   const durationInput = _getDurationInput(fields);
   const durationField = _getDurationField(fields);
   timeInput.value = startTime;
   durationInput.value = '30';

   fields.setFixedDurationScheduleMode({
      lockDuration: true,
      durationMinutes,
   });
   const options = fields.getScheduleTimeOptions();

   assert.equal(timeInput.disabled, false);
   assert.equal(durationInput.disabled, true);
   assert.equal(durationInput.value, String(durationMinutes));
   assert.equal(durationField.classList.contains('is-disabled'), true);
   assert.deepEqual(options, {
      startTime,
      durationMinutes: null,
   });
});


test('Test_MakeScheduleItemTimeFields_TestPickerChange_ExpectSynced', () => {
   const originalInit = ConsoleDateFactory.initTimePicker;
   const changedTime = ZooClockTimeHelper.displayString(14, 30);
   let capturedOptions = null;
   const calendarContainer = document.createElement('div');
   const instance = {
      calendarContainer,
      input: { value: TIME_1_15_PM },
      clear() {},
      set() {},
   };

   ConsoleDateFactory.initTimePicker = (_inputEl, options) => {
      capturedOptions = options;
      options.onReady([], '', instance);
      return instance;
   };

   using cleanup = deferCleanup(() => {
      ConsoleDateFactory.initTimePicker = originalInit;
   });

   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   capturedOptions.onChange([], changedTime, instance);
   const options = fields.getScheduleTimeOptions();
   const timeInput = _getTimeInput(fields);

   assert.equal(capturedOptions.clickOpens, false);
   assert.equal(timeInput.getAttribute('aria-haspopup'), 'dialog');
   assert.equal(timeInput.getAttribute('aria-expanded'), 'false');
   assert.deepEqual(options, {
      startTime: changedTime,
      durationMinutes: null,
   });
});


test('Test_MakeScheduleItemTimeFields_TestPickerChangeWhileLocked_ExpectEmpty', () => {
   const originalInit = ConsoleDateFactory.initTimePicker;
   let capturedOptions = null;
   const calendarContainer = document.createElement('div');
   const instance = {
      calendarContainer,
      input: { value: TIME_1_15_PM },
      clear() {},
      set() {},
   };

   ConsoleDateFactory.initTimePicker = (_inputEl, options) => {
      capturedOptions = options;
      options.onReady([], '', instance);
      return instance;
   };

   using cleanup = deferCleanup(() => {
      ConsoleDateFactory.initTimePicker = originalInit;
   });

   const fields = ScheduleItemTimeFields.makeScheduleItemTimeFields({
      timeLabel: SCHEDULE_TIME,
      durationLabel: 'Duration',
   });
   fields.setFixedTimeScheduleMode({ lockTimes: true });
   capturedOptions.onChange([], ZooClockTimeHelper.displayString(15, 0), instance);
   const options = fields.getScheduleTimeOptions();

   assert.deepEqual(options, {
      startTime: '',
      durationMinutes: null,
   });
});
