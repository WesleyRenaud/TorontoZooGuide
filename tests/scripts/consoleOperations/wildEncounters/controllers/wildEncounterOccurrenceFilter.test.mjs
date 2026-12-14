import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ScheduleTimesCheckboxField } from '../../../../../scripts/consoleOperations/forms/scheduleTimesCheckboxField.js';
import { OccurrenceFilterController } from '../../../../../scripts/consoleOperations/helpers/occurrenceFilterController.js';
import { WildEncounterOccurrenceFilter } from '../../../../../scripts/consoleOperations/wildEncounters/controllers/wildEncounterOccurrenceFilter.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

test('Test_CreateWildEncounterOccurrenceFilterController_TestCreate_ExpectFilter', () => {
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   OccurrenceFilterController.createOccurrenceFilterController = () => ({ filter: true });
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'list' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   const created = WildEncounterOccurrenceFilter.createWildEncounterOccurrenceFilterController({
      wildEncounterEl: { value: 'Giraffe' },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });

   assert.deepEqual(created, { filter: true });
});


test('Test_CreateWildEncounterOccurrenceFilterController_TestSelectionValues_ExpectEncounter', () => {
   const wildEncounter = 'Giraffe';
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'list' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   WildEncounterOccurrenceFilter.createWildEncounterOccurrenceFilterController({
      wildEncounterEl: { value: wildEncounter },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const selection = captured.getSelectionValues();

   assert.deepEqual(selection, { wildEncounter });
});


test('Test_CreateWildEncounterOccurrenceFilterController_TestLoadOccurrences_ExpectClientOccurrences', async () => {
   const wildEncounter = 'Giraffe';
   const time = ZooClockTimeHelper.displayString(13, 0);
   const occurrences = [{ time }];
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   const originalGet = ConsoleOperationsClient.getWildEncounterOccurrences;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'list' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};
   ConsoleOperationsClient.getWildEncounterOccurrences = async () => ({ occurrences });

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
      ConsoleOperationsClient.getWildEncounterOccurrences = originalGet;
   });

   WildEncounterOccurrenceFilter.createWildEncounterOccurrenceFilterController({
      wildEncounterEl: { value: wildEncounter },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const loaded = await captured.loadOccurrences({ wildEncounter });

   assert.deepEqual(loaded, occurrences);
});


test('Test_CreateWildEncounterOccurrenceFilterController_TestPopulateTimes_ExpectUpdate', () => {
   const times = [ZooClockTimeHelper.displayString(11, 0)];
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   let captured;
   const updates = [];
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'list' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = (...args) => {
      updates.push(args);
   };

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   WildEncounterOccurrenceFilter.createWildEncounterOccurrenceFilterController({
      wildEncounterEl: { value: 'Giraffe' },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   captured.populateTimes(times);

   assert.equal(updates.length, 1);
   assert.deepEqual(updates.at(Position.FIRST)[Position.SECOND].times, times);
});
