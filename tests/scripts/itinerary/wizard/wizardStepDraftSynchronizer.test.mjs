import assert from 'node:assert/strict';
import test from 'node:test';

import { WizardStepDraftSynchronizer } from '../../../../scripts/itinerary/wizard/wizardStepDraftSynchronizer.js';
import { makeNoonDate } from '../../helpers/visitDateMock.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const TIME_10_00_AM = ZooClockTimeHelper.displayString(10, 0);
const TIME_4_00_PM = ZooClockTimeHelper.displayString(16, 0);

test('Test_ResolveDateStepDraftUpdate_TestInvalidDate_ExpectNull', () => {
   const wizardDate = DATE_2026_06_15;

   const update = WizardStepDraftSynchronizer.resolveDateStepDraftUpdate({
      currentDate: null,
      wizardDate,
   });

   assert.equal(update, null);
});


test('Test_ResolveDateStepDraftUpdate_TestUnchanged_ExpectNull', () => {
   const year = 2026;
   const monthIndex = 5;
   const day = 15;
   const wizardDate = DATE_2026_06_15;

   const update = WizardStepDraftSynchronizer.resolveDateStepDraftUpdate({
      currentDate: makeNoonDate(year, monthIndex, day),
      wizardDate,
   });

   assert.equal(update, null);
});


test('Test_ResolveDateStepDraftUpdate_TestChanged_ExpectDate', () => {
   const year = 2026;
   const monthIndex = 5;
   const day = 16;
   const wizardDate = DATE_2026_06_15;

   const update = WizardStepDraftSynchronizer.resolveDateStepDraftUpdate({
      currentDate: makeNoonDate(year, monthIndex, day),
      wizardDate,
   });

   assert.equal(update, `${year}-06-${day}`);
});


test('Test_ResolveDateStepTimesUpdate_TestUnchanged_ExpectNull', () => {
   const arrivalTime = TIME_10_00_AM;
   const departureTime = TIME_4_00_PM;

   const update = WizardStepDraftSynchronizer.resolveDateStepTimesUpdate({
      currentArrivalTime: arrivalTime,
      currentDepartureTime: departureTime,
      wizardArrivalTime: arrivalTime,
      wizardDepartureTime: departureTime,
   });

   assert.equal(update, null);
});


test('Test_ResolveDateStepTimesUpdate_TestChanged_ExpectTimes', () => {
   const arrivalTime = TIME_10_00_AM;
   const departureTime = TIME_4_00_PM;
   const wizardArrivalTime = ZooClockTimeHelper.displayString(9, 30);

   const update = WizardStepDraftSynchronizer.resolveDateStepTimesUpdate({
      currentArrivalTime: arrivalTime,
      currentDepartureTime: departureTime,
      wizardArrivalTime,
      wizardDepartureTime: '',
   });

   assert.deepEqual(update, {
      arrivalTime,
      departureTime,
   });
});


test('Test_ShouldSyncSelectionStepDraft_TestMissingConfig_ExpectFalse', () => {
   const stepController = { getSelectionSnapshot: async () => [] };

   const shouldSync = WizardStepDraftSynchronizer.shouldSyncSelectionStepDraft({
      stepConfig: null,
      stepController,
   });

   assert.equal(shouldSync, false);
});


test('Test_ShouldSyncSelectionStepDraft_TestSkipClosing_ExpectFalse', () => {
   const stepConfig = { selectionKey: 'animals' };
   const stepController = {
      getSelectionSnapshot: async () => [],
      shouldSkipClosingSelectionSync: () => true,
   };

   const shouldSync = WizardStepDraftSynchronizer.shouldSyncSelectionStepDraft({
      stepConfig,
      stepController,
   });

   assert.equal(shouldSync, false);
});


test('Test_ShouldSyncSelectionStepDraft_TestReady_ExpectTrue', () => {
   const stepConfig = { selectionKey: 'animals' };
   const stepController = {
      getSelectionSnapshot: async () => [],
      shouldSkipClosingSelectionSync: () => false,
   };

   const shouldSync = WizardStepDraftSynchronizer.shouldSyncSelectionStepDraft({
      stepConfig,
      stepController,
   });

   assert.equal(shouldSync, true);
});


test('Test_IsWizardDateStep_TestDate_ExpectTrue', () => {
   const stepKey = 'date';

   const isDateStep = WizardStepDraftSynchronizer.isWizardDateStep(stepKey);

   assert.equal(isDateStep, true);
});


test('Test_IsWizardDateStep_TestAnimals_ExpectFalse', () => {
   const stepKey = 'animals';

   const isDateStep = WizardStepDraftSynchronizer.isWizardDateStep(stepKey);

   assert.equal(isDateStep, false);
});
