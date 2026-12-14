import assert from 'node:assert/strict';
import test from 'node:test';

import { GuardiansTalkScheduleTimesFilter } from '../../../../../scripts/consoleOperations/guardiansTalks/controllers/guardiansTalkScheduleTimesFilter.js';
import { ScheduleTimesCheckboxField } from '../../../../../scripts/consoleOperations/forms/scheduleTimesCheckboxField.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_10_00_AM = ZooClockTimeHelper.displayString(10, 0);

test('Test_CreateGuardiansTalkScheduleTimesFilterController_TestRefreshAndClear_ExpectUpdates', async () => {
   const updates = [];
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'times' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = (...args) => { updates.push(args); };

   using cleanup = deferCleanup(() => {
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   const controller = GuardiansTalkScheduleTimesFilter.createGuardiansTalkScheduleTimesFilterController({
      talkNameEl: { value: 'Tiger' },
      locationEl: { value: 'Eurasia' },
      timesEl: {},
      loadScheduleTimes: async () => [ZooClockTimeHelper.displayString(11, 0), ZooClockTimeHelper.displayString(14, 0)],
   });

   await controller.refresh();
   assert.equal(updates.at(-1)[1].times.length, 2);

   controller.clear();
   assert.deepEqual(updates.at(-1)[1].times, []);
   assert.equal(updates.at(-1)[1].hasSelectedEntity, false);

   const emptyController = GuardiansTalkScheduleTimesFilter.createGuardiansTalkScheduleTimesFilterController({
      talkNameEl: { value: '' },
      locationEl: { value: '' },
      timesEl: {},
      loadScheduleTimes: async () => ['should-not-load'],
   });
   await emptyController.refresh();
   assert.deepEqual(updates.at(-1)[1].times, []);

   const failing = GuardiansTalkScheduleTimesFilter.createGuardiansTalkScheduleTimesFilterController({
      talkNameEl: { value: 'Tiger' },
      locationEl: { value: 'Eurasia' },
      timesEl: {},
      loadScheduleTimes: async () => { throw new Error('fail'); },
   });
   await failing.refresh();
   assert.deepEqual(updates.at(-1)[1].times, []);
});


test('Test_CreateGuardiansTalkScheduleTimesFilterController_TestDefaultLoader_ExpectClientTimes', async () => {
   const { ConsoleOperationsClient } = await import(
      '../../../../../scripts/api/consoleOperationsClient.js'
   );
   const originalGet = ConsoleOperationsClient.getGuardiansTalkScheduleTimes;
   const updates = [];
   const originalResolve = ScheduleTimesCheckboxField.resolveScheduleTimesListEl;
   const originalUpdate = ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList;
   ScheduleTimesCheckboxField.resolveScheduleTimesListEl = () => ({ id: 'times' });
   ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = (...args) => { updates.push(args); };
   ConsoleOperationsClient.getGuardiansTalkScheduleTimes = async ({ talk, location }) => {
      assert.equal(talk, 'Tiger');
      assert.equal(location, 'Eurasia');
      return { times: [TIME_10_00_AM] };
   };

   using cleanup = deferCleanup(() => {
      ConsoleOperationsClient.getGuardiansTalkScheduleTimes = originalGet;
      ScheduleTimesCheckboxField.resolveScheduleTimesListEl = originalResolve;
      ScheduleTimesCheckboxField.updateScheduleTimesCheckboxList = originalUpdate;
   });

   const controller = GuardiansTalkScheduleTimesFilter.createGuardiansTalkScheduleTimesFilterController({
      talkNameEl: { value: 'Tiger' },
      locationEl: { value: 'Eurasia' },
      timesEl: {},
   });
   await controller.refresh();
   assert.deepEqual(updates.at(-1)[1].times, [TIME_10_00_AM]);
});
