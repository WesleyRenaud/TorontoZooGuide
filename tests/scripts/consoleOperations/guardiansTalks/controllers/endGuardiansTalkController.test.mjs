import assert from 'node:assert/strict';
import test from 'node:test';

import { EndGuardiansTalkController } from '../../../../../scripts/consoleOperations/guardiansTalks/controllers/endGuardiansTalkController.js';
import { EndRecurringScheduleFormController } from '../../../../../scripts/consoleOperations/forms/endRecurringScheduleFormController.js';
import { ScheduleTimesCheckboxField } from '../../../../../scripts/consoleOperations/forms/scheduleTimesCheckboxField.js';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const TIGER_TALK = 'Tiger Talk';
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);

installDomTestHooks();


test('Test_CreateEndGuardiansTalkScheduleController_TestWiring_ExpectFormCallbacks', async () => {
   const originalCreate = EndRecurringScheduleFormController.createEndRecurringScheduleFormController;
   const originalGetTimes = ScheduleTimesCheckboxField.getSelectedScheduleTimes;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalPopulate = ConsoleDropdownPopulator.populateGuardiansTalkDropdown;
   const originalEnd = ConsoleOperationsClient.endGuardiansTalkSchedule;
   let captured;
   const filterCalls = [];

   EndRecurringScheduleFormController.createEndRecurringScheduleFormController = (options) => {
      captured = options;
      return { controller: true };
   };
   ScheduleTimesCheckboxField.getSelectedScheduleTimes = () => [TIME_11_00_AM];
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.resetFormFields = (...args) => { filterCalls.push(['reset', ...args]); };
   ConsoleDropdownPopulator.populateGuardiansTalkDropdown = (...args) => { filterCalls.push(['populate', ...args]); };
   ConsoleOperationsClient.endGuardiansTalkSchedule = async (payload) => payload;

   const talkNameEl = document.createElement('select');
   talkNameEl.value = TIGER_TALK;
   const locationEl = document.createElement('select');
   locationEl.value = 'Eurasia';
   const enclosureFieldEl = document.createElement('div');
   const enclosureEl = document.createElement('select');
   enclosureFieldEl.appendChild(enclosureEl);
   const talkLocationFilterController = {
      refreshLocations: async () => { filterCalls.push('refreshLocations'); },
      clear: () => { filterCalls.push('clearTalk'); },
   };
   const scheduleTimesFilterController = {
      refresh: async () => { filterCalls.push('refreshTimes'); },
      clear: () => { filterCalls.push('clearTimes'); },
   };

   using cleanup = deferCleanup(() => {
      EndRecurringScheduleFormController.createEndRecurringScheduleFormController = originalCreate;
      ScheduleTimesCheckboxField.getSelectedScheduleTimes = originalGetTimes;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleDropdownPopulator.populateGuardiansTalkDropdown = originalPopulate;
      ConsoleOperationsClient.endGuardiansTalkSchedule = originalEnd;
   });

   const result = EndGuardiansTalkController.createEndGuardiansTalkScheduleController({
      talkNameEl,
      locationEl,
      enclosureEl,
      timesEl: {},
      endDateEl: {},
      talkLocationFilterController,
      scheduleTimesFilterController,
   });

   assert.deepEqual(result, { controller: true });
   assert.equal(captured.loadErrorMessage, Strings.loadErrors.locations);
   assert.deepEqual(captured.getSelectionValues(), {
      talk: TIGER_TALK,
      location: 'Eurasia',
      times: [TIME_11_00_AM],
      enclosure_name: '',
   });
   assert.equal(
      captured.validateSelection({ talk: '', location: '', times: [] }),
      Strings.validation.entityRequired(Strings.labels.location)
   );
   assert.equal(
      captured.validateSelection({ talk: '', location: 'Eurasia', times: [] }),
      Strings.validation.entityRequired(Strings.labels.talkName)
   );
   assert.equal(
      captured.validateSelection({ talk: 'Tiger', location: 'Eurasia', times: [] }),
      Strings.validation.entityRequired(Strings.labels.talkTimes)
   );
   assert.equal(
      captured.validateSelection({ talk: 'Tiger', location: 'Eurasia', times: [TIME_11_00_AM] }),
      null
   );

   await captured.prepareForm();
   assert.ok(filterCalls.includes('refreshLocations'));
   assert.ok(filterCalls.includes('refreshTimes'));

   captured.resetSelection();
   assert.ok(filterCalls.includes('clearTalk'));
   assert.ok(filterCalls.includes('clearTimes'));
   assert.deepEqual(
      await captured.submitEndSchedule({
         talk: 'Tiger',
         location: 'Eurasia',
         times: [TIME_11_00_AM],
         endDate: '',
         enclosure_name: '',
      }),
      {
         talk: 'Tiger',
         location: 'Eurasia',
         times: [TIME_11_00_AM],
         endDate: null,
         enclosure_name: '',
      }
   );

   filterCalls.length = 0;
   await locationEl.listeners.change();
   assert.deepEqual(filterCalls, ['clearTimes']);

   filterCalls.length = 0;
   await talkNameEl.listeners.change();
   assert.deepEqual(filterCalls, ['clearTimes', 'refreshTimes']);
   assert.equal(
      captured.successMessage({ talk: 'Tiger', location: 'Eurasia' }),
      Strings.status.guardiansTalkScheduleEnded({ talk: 'Tiger', location: 'Eurasia' })
   );
});


test('Test_CreateEndGuardiansTalkScheduleController_TestResetWithoutFilter_ExpectPopulate', () => {
   const originalCreate = EndRecurringScheduleFormController.createEndRecurringScheduleFormController;
   const originalPopulate = ConsoleDropdownPopulator.populateGuardiansTalkDropdown;
   const originalGetTimes = ScheduleTimesCheckboxField.getSelectedScheduleTimes;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   let captured;
   const populateCalls = [];

   EndRecurringScheduleFormController.createEndRecurringScheduleFormController = (options) => {
      captured = options;
      return {};
   };
   ScheduleTimesCheckboxField.getSelectedScheduleTimes = () => [];
   ConsoleDropdownPopulator.populateGuardiansTalkDropdown = (...args) => {
      populateCalls.push(args);
   };
   ControllerHelper.getFieldValue = () => '';
   ControllerHelper.resetFormFields = () => {};

   using cleanup = deferCleanup(() => {
      EndRecurringScheduleFormController.createEndRecurringScheduleFormController = originalCreate;
      ConsoleDropdownPopulator.populateGuardiansTalkDropdown = originalPopulate;
      ScheduleTimesCheckboxField.getSelectedScheduleTimes = originalGetTimes;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
   });

   const talkNameEl = document.createElement('select');
   EndGuardiansTalkController.createEndGuardiansTalkScheduleController({
      talkNameEl,
      locationEl: document.createElement('select'),
      timesEl: {},
      endDateEl: {},
   });

   captured.resetSelection();
   assert.equal(populateCalls.length, 1);
   assert.deepEqual(populateCalls.at(Position.FIRST)[Position.SECOND], []);

   const talkInputEl = document.createElement('input');
   talkInputEl.value = 'Old Talk';
   EndGuardiansTalkController.createEndGuardiansTalkScheduleController({
      talkNameEl: talkInputEl,
      locationEl: document.createElement('select'),
      timesEl: {},
      endDateEl: {},
   });
   captured.resetSelection();
   assert.equal(talkInputEl.value, '');
});
