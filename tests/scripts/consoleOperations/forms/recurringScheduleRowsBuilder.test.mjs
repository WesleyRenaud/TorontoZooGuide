import assert from 'node:assert/strict';
import test from 'node:test';

import { RecurringScheduleRowsBuilder } from '../../../../scripts/consoleOperations/forms/recurringScheduleRowsBuilder.js';
import { ConsoleDateFactory } from '../../../../scripts/datePickers/consoleDateFactory.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const WILD_ENCOUNTER_ROW_ID_PREFIX = 'wildEncounterScheduleRow';
const GUARDIANS_TALK_ROW_ID_PREFIX = 'guardiansTalkScheduleRow';

installDomTestHooks();


function _stubTimePicker() {
   const original = ConsoleDateFactory.initTimePicker;
   const inits = [];
   ConsoleDateFactory.initTimePicker = (el) => {
      inits.push(el);
   };

   return {
      inits,
      restore: () => {
         ConsoleDateFactory.initTimePicker = original;
      },
   };
}


test('Test_CreateDayCheckbox_TestChecked_ExpectOption', () => {
   const rowIndex = 1;
   const dayKey = 'monday';
   const label = 'Monday';
   const checked = true;

   const { inputEl, optionLabelEl } = RecurringScheduleRowsBuilder.createDayCheckbox({
      rowIdPrefix: WILD_ENCOUNTER_ROW_ID_PREFIX,
      rowIndex,
      dayKey,
      label,
      checked,
   });

   assert.equal(inputEl.id, `${WILD_ENCOUNTER_ROW_ID_PREFIX}${rowIndex}${dayKey}`);
   assert.equal(inputEl.checked, checked);
   assert.match(optionLabelEl.textContent, new RegExp(label));
});


test('Test_CreateScheduleRow_TestAllowRemove_ExpectRowParts', () => {
   const original = ConsoleDateFactory.initTimePicker;
   const inits = [];
   const time = ZooClockTimeHelper.displayString(11, 0);
   ConsoleDateFactory.initTimePicker = (el) => {
      inits.push(el);
   };

   using cleanup = deferCleanup(() => {
      ConsoleDateFactory.initTimePicker = original;
   });

   const row = RecurringScheduleRowsBuilder.createScheduleRow({
      rowIdPrefix: WILD_ENCOUNTER_ROW_ID_PREFIX,
      timeLabel: Strings.labels.encounterTime,
      rowIndex: 0,
      initialRow: { time, monday: true },
      allowRemove: true,
   });

   assert.equal(row.rowEl.className, 'console-operations-schedule-row');
   assert.equal(row.timeInputEl.placeholder, Strings.placeholders.time);
   assert.equal(row.dayInputEls.monday.checked, true);
   assert.ok(row.removeButtonEl);
   assert.equal(inits.length, 1);
});


test('Test_CreateScheduleRow_TestDisallowRemove_ExpectNoRemoveButton', () => {
   const original = ConsoleDateFactory.initTimePicker;
   ConsoleDateFactory.initTimePicker = () => {};

   using cleanup = deferCleanup(() => {
      ConsoleDateFactory.initTimePicker = original;
   });

   const row = RecurringScheduleRowsBuilder.createScheduleRow({
      rowIdPrefix: WILD_ENCOUNTER_ROW_ID_PREFIX,
      timeLabel: Strings.labels.encounterTime,
      rowIndex: 2,
      allowRemove: false,
   });

   assert.equal(row.removeButtonEl, null);
});


test('Test_CreateScheduleRow_TestGuardiansTalkPrefix_ExpectTalkIdsAndLabel', () => {
   const timePicker = _stubTimePicker();

   using cleanup = deferCleanup(timePicker.restore);

   const rowIndex = 1;
   const row = RecurringScheduleRowsBuilder.createScheduleRow({
      rowIdPrefix: GUARDIANS_TALK_ROW_ID_PREFIX,
      timeLabel: Strings.labels.talkTime,
      rowIndex,
   });

   assert.equal(row.timeInputEl.id, `${GUARDIANS_TALK_ROW_ID_PREFIX}${rowIndex}Time`);
   assert.equal(row.timeInputEl.getAttribute('aria-label'), Strings.labels.talkTime);
   assert.equal(
      row.dayInputEls.monday.id,
      `${GUARDIANS_TALK_ROW_ID_PREFIX}${rowIndex}monday`
   );
});


test('Test_CreateScheduleRow_TestWildEncounterPrefix_ExpectEncounterIdsAndLabel', () => {
   const timePicker = _stubTimePicker();

   using cleanup = deferCleanup(timePicker.restore);

   const rowIndex = 1;
   const row = RecurringScheduleRowsBuilder.createScheduleRow({
      rowIdPrefix: WILD_ENCOUNTER_ROW_ID_PREFIX,
      timeLabel: Strings.labels.encounterTime,
      rowIndex,
   });

   assert.equal(row.timeInputEl.id, `${WILD_ENCOUNTER_ROW_ID_PREFIX}${rowIndex}Time`);
   assert.equal(row.timeInputEl.getAttribute('aria-label'), Strings.labels.encounterTime);
   assert.equal(
      row.dayInputEls.monday.id,
      `${WILD_ENCOUNTER_ROW_ID_PREFIX}${rowIndex}monday`
   );
});
