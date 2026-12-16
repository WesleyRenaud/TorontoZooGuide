import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ScheduleTimesCheckboxField } from '../../../../../scripts/consoleOperations/forms/scheduleTimesCheckboxField.js';
import { WildEncounterScheduleTimesFilter } from '../../../../../scripts/consoleOperations/wildEncounters/controllers/wildEncounterScheduleTimesFilter.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { ConsoleScheduleTimesCheckboxFieldBuilder } from '../../../../../scripts/consoleOperations/templates/consoleScheduleTimesCheckboxFieldBuilder.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST;
const ENCOUNTER_TIMES = 'Encounter times';
const TIME_1_30_AM = ZooClockTimeHelper.displayString(1, 30);
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);
const TIME_3_30_PM = ZooClockTimeHelper.displayString(15, 30);
const TIME_4_00_PM = ZooClockTimeHelper.displayString(16, 0);

installDomTestHooks();


test('Test_CreateWildEncounterScheduleTimesFilterController_TestSelectedEncounter_ExpectTimesLoaded', async () => {
   const wildEncounterEl = document.createElement('select');
   const fieldEl = ConsoleScheduleTimesCheckboxFieldBuilder.createScheduleTimesCheckboxField({
      label: ENCOUNTER_TIMES,
      inputId: 'testWildEncounterScheduleTimes',
   });
   const timesEl = fieldEl.querySelector('.console-operations-schedule-times-list');
   wildEncounterEl.value = AFRICAN_RAINFOREST;

   const controller = WildEncounterScheduleTimesFilter.createWildEncounterScheduleTimesFilterController({
      wildEncounterEl,
      timesEl,
      loadScheduleTimes: async ({ wildEncounter }) => {
         assert.equal(wildEncounter, AFRICAN_RAINFOREST);
         return [ TIME_2_00_PM, TIME_3_30_PM ];
      },
   });

   await controller.refresh();

   const checkboxes = [
      ...timesEl.children ?? [],
   ].flatMap((optionEl) =>
      (optionEl.children ?? []).filter((child) => child.type === 'checkbox')
   );

   assert.equal(timesEl.hidden, false);
   assert.equal(checkboxes.length, 2);
   assert.equal(checkboxes.at(Position.FIRST).value, TIME_2_00_PM);
   assert.equal(checkboxes.at(Position.SECOND).value, TIME_3_30_PM);
   assert.equal(checkboxes.at(Position.FIRST).checked, false);
});


test('Test_CreateWildEncounterScheduleTimesFilterController_TestSingleTime_ExpectAutoSelect', async () => {
   const wildEncounterEl = document.createElement('select');
   const fieldEl = ConsoleScheduleTimesCheckboxFieldBuilder.createScheduleTimesCheckboxField({
      label: ENCOUNTER_TIMES,
      inputId: 'testWildEncounterScheduleTimesSingle',
   });
   const timesEl = fieldEl.querySelector('.console-operations-schedule-times-list');
   wildEncounterEl.value = AFRICAN_RAINFOREST;

   const controller = WildEncounterScheduleTimesFilter.createWildEncounterScheduleTimesFilterController({
      wildEncounterEl,
      timesEl,
      loadScheduleTimes: async () => [ TIME_1_30_AM ],
   });

   await controller.refresh();

   assert.equal(
      timesEl.querySelector('.console-operations-schedule-times-single')?.textContent,
      TIME_1_30_AM
   );

   assert.deepEqual(ScheduleTimesCheckboxField.getSelectedScheduleTimes(timesEl), [ TIME_1_30_AM ]);
});


test('Test_CreateWildEncounterScheduleTimesFilterController_TestDefaultLoaderClearAndError_ExpectHandled', async () => {
   const wildEncounterEl = document.createElement('select');
   const fieldEl = ConsoleScheduleTimesCheckboxFieldBuilder.createScheduleTimesCheckboxField({
      label: ENCOUNTER_TIMES,
      inputId: 'testWildEncounterScheduleTimesDefault',
   });
   const timesEl = fieldEl.querySelector('.console-operations-schedule-times-list');
   const { ConsoleOperationsClient } = await import(
      '../../../../../scripts/api/consoleOperationsClient.js'
   );
   const originalGet = ConsoleOperationsClient.getWildEncounterScheduleTimes;
   ConsoleOperationsClient.getWildEncounterScheduleTimes = async ({ wildEncounter }) => {
      assert.equal(wildEncounter, 'Giraffe');
      return { times: [ TIME_4_00_PM ] };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getWildEncounterScheduleTimes = originalGet;
   });

   const controller = WildEncounterScheduleTimesFilter.createWildEncounterScheduleTimesFilterController({
      wildEncounterEl,
      timesEl,
   });

   wildEncounterEl.value = 'Giraffe';
   await controller.refresh();
   assert.deepEqual(ScheduleTimesCheckboxField.getSelectedScheduleTimes(timesEl), [ TIME_4_00_PM ]);

   controller.clear();
   assert.deepEqual(ScheduleTimesCheckboxField.getSelectedScheduleTimes(timesEl), []);

   wildEncounterEl.value = '';
   await controller.refresh();
   assert.deepEqual(ScheduleTimesCheckboxField.getSelectedScheduleTimes(timesEl), []);

   const failing = WildEncounterScheduleTimesFilter.createWildEncounterScheduleTimesFilterController({
      wildEncounterEl,
      timesEl,
      loadScheduleTimes: async () => {
         throw new Error('load failed');
      },
   });
   wildEncounterEl.value = 'Giraffe';
   await failing.refresh();
   assert.deepEqual(ScheduleTimesCheckboxField.getSelectedScheduleTimes(timesEl), []);
});
