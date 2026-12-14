import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ScheduleTimesCheckboxField } from '../../../../../scripts/consoleOperations/forms/scheduleTimesCheckboxField.js';
import { GuardiansTalkOccurrenceFilter } from '../../../../../scripts/consoleOperations/guardiansTalks/controllers/guardiansTalkOccurrenceFilter.js';
import { OccurrenceFilterController } from '../../../../../scripts/consoleOperations/helpers/occurrenceFilterController.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);

test('Test_CreateGuardiansTalkOccurrenceFilterController_TestSelectionValues_ExpectTalkAndLocation', () => {
   const talk = 'Tiger';
   const location = 'Eurasia';
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({});
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: location },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const selection = captured.getSelectionValues();

   assert.deepEqual(selection, { talk, location, enclosure_name: '' });
});


test('Test_CreateGuardiansTalkOccurrenceFilterController_TestSelectionReady_ExpectFalse', () => {
   const talk = 'Tiger';
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({});
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: '' },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const ready = captured.isSelectionReady({ talk, location: '' });

   assert.equal(ready, false);
});


test('Test_CreateGuardiansTalkOccurrenceFilterController_TestSelectionReady_ExpectTrue', () => {
   const talk = 'Tiger';
   const location = 'Eurasia';
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({});
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: location },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const ready = captured.isSelectionReady({ talk, location });

   assert.equal(ready, true);
});


test('Test_CreateGuardiansTalkOccurrenceFilterController_TestLoadOccurrences_ExpectClientOccurrences', async () => {
   const talk = 'Tiger';
   const location = 'Eurasia';
   const time = TIME_11_00_AM;
   const occurrences = [{ time }];
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   const originalGet = ConsoleOperationsClient.getGuardiansTalkOccurrences;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({});
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};
   ConsoleOperationsClient.getGuardiansTalkOccurrences = async () => ({ occurrences });

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
      ConsoleOperationsClient.getGuardiansTalkOccurrences = originalGet;
   });

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: location },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const loaded = await captured.loadOccurrences({ talk, location });

   assert.deepEqual(loaded, occurrences);
});


test('Test_CreateGuardiansTalkOccurrenceFilterController_TestLoadOccurrencesMissing_ExpectEmpty', async () => {
   const talk = 'Tiger';
   const location = 'Eurasia';
   const originalCreate = OccurrenceFilterController.createOccurrenceFilterController;
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   const originalGet = ConsoleOperationsClient.getGuardiansTalkOccurrences;
   let captured;
   OccurrenceFilterController.createOccurrenceFilterController = (options) => {
      captured = options;
      return { filter: true };
   };
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({});
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = () => {};
   ConsoleOperationsClient.getGuardiansTalkOccurrences = async () => null;

   using cleanup = deferCleanup(() => {
      OccurrenceFilterController.createOccurrenceFilterController = originalCreate;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
      ConsoleOperationsClient.getGuardiansTalkOccurrences = originalGet;
   });

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: location },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   const loaded = await captured.loadOccurrences({ talk, location });

   assert.deepEqual(loaded, []);
});


test('Test_CreateGuardiansTalkOccurrenceFilterController_TestPopulateTimes_ExpectUpdate', () => {
   const talk = 'Tiger';
   const location = 'Eurasia';
   const time = TIME_11_00_AM;
   const times = [time];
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

   GuardiansTalkOccurrenceFilter.createGuardiansTalkOccurrenceFilterController({
      talkNameEl: { value: talk },
      locationEl: { value: location },
      dateEl: { value: DATE_2026_06_15 },
      timesEl: {},
   });
   captured.populateTimes(times);

   assert.equal(updates.length, 1);
   assert.deepEqual(updates.at(Position.FIRST)[Position.SECOND].times, times);
   assert.equal(updates.at(Position.FIRST)[Position.SECOND].hasSelectedEntity, true);
   assert.equal(updates.at(Position.FIRST)[Position.SECOND].hasDate, true);
});
