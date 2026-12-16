import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { WizardSaveIssuesFragment } from '../../../../scripts/itinerary/wizard/wizardSaveIssuesFragment.js';
import { Strings } from '../../../../scripts/strings.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_13_00 = ZooClockTimeHelper.timeKeyString(13, 0);
const TIME_13_45 = ZooClockTimeHelper.timeKeyString(13, 45);
const savedItinerary = {
   date: VisitDateValidator.isoDateString(2026, 6, 15),
   animals: [{ species: TestPlaces.animals.AFRICAN_LION, exhibit: TestPlaces.exhibits.AFRICA_SAVANNA }],
   saveIssues: [{
      type: 'wildEncounterTimeConflict',
      items: [{
         name: TestPlaces.encounters.FROM_HOWLS_TO_HONKS,
         start_time: TIME_13_00,
         end_time: TIME_13_45,
      }],
   }],
};

const selectedEncounter = {
   name: TestPlaces.encounters.FROM_HOWLS_TO_HONKS,
   start_time: TIME_13_00,
   end_time: TIME_13_45,
};

const _closed = 'closed';


test('Test_ShowWizardSaveIssuesPopup_TestShowWizardSaveIssuesPopupNoOpsWhenThereAreNoSave_ExpectOk', () => {
   const noticeCalls = [];
   const itinerary = { date: savedItinerary.date, saveIssues: [] };

   WizardSaveIssuesFragment.showWizardSaveIssuesPopup(
      itinerary,
      {
         showNoticePopup: (config) => {
            noticeCalls.push(config);
         },
         saveFinalItinerary: async () => {},
      }
   );

   assert.equal(noticeCalls.length, 0);
});


test('Test_ShowWizardSaveIssuesPopup_TestShowWizardSaveIssuesPopupConfirmsCloseThroughProceedConfirmation_ExpectOk', () => {
   let noticeConfig = null;
   let proceedConfig = null;
   const closeCalls = [];

   WizardSaveIssuesFragment.showWizardSaveIssuesPopup(savedItinerary, {
      createSaveIssues: () => ({
         content: {},
         conflictGroups: [],
      }),
      showNoticePopup: (config) => {
         noticeConfig = config;
      },
      showProceedConfirmation: (config) => {
         proceedConfig = config;
      },
      saveFinalItinerary: async () => {},
   });
   noticeConfig?.onClose({
      close: () => {
         closeCalls.push(_closed);
      },
   });

   assert.equal(
      proceedConfig?.title,
      Strings.itinerary.confirmation.closeSaveIssuesTitle
   );
   assert.equal(
      proceedConfig?.message,
      Strings.itinerary.confirmation.proceedWithoutConflictSelectionMessage
   );

   proceedConfig?.onConfirm();

   assert.deepEqual(closeCalls, [_closed]);
});


test('Test_ShowWizardSaveIssuesPopup_TestShowWizardSaveIssuesPopupReturnsFalseWhenConflictSelectionIsUnresolved_ExpectOk', async () => {
   let noticeConfig = null;

   WizardSaveIssuesFragment.showWizardSaveIssuesPopup(savedItinerary, {
      createSaveIssues: () => ({
         content: {},
         conflictGroups: [{ items: [selectedEncounter] }],
      }),
      confirmSaveIssues: async () => false,
      showNoticePopup: (config) => {
         noticeConfig = config;
      },
      showProceedConfirmation: () => {},
      saveFinalItinerary: async () => {},
   });

   const result = await noticeConfig?.onConfirm({
      close: () => {},
   });

   assert.equal(result, false);
});


test('Test_ShowWizardSaveIssuesPopup_TestShowWizardSaveIssuesPopupSavesResolvedConflictsAndClosesOnConfirm_ExpectOk', async () => {
   let noticeConfig = null;
   const saveCalls = [];
   const closeCalls = [];
   const resolvedItinerary = {
      ...savedItinerary,
      wildEncounters: [selectedEncounter],
   };
   const saveOptions = { overridingConflictingGuardiansTalks: true };

   WizardSaveIssuesFragment.showWizardSaveIssuesPopup(savedItinerary, {
      createSaveIssues: () => ({
         content: {},
         conflictGroups: [{ items: [selectedEncounter] }],
      }),
      confirmSaveIssues: async (_groups, onResolved) => {
         await onResolved([selectedEncounter]);
         return true;
      },
      buildResolvedItinerary: (_itinerary, selectedItems) => ({
         ...savedItinerary,
         wildEncounters: selectedItems,
      }),
      showNoticePopup: (config) => {
         noticeConfig = config;
      },
      showProceedConfirmation: () => {},
      saveFinalItinerary: async (itinerary, options) => {
         saveCalls.push({ itinerary, options });
      },
   });

   const result = await noticeConfig?.onConfirm({
      close: () => {
         closeCalls.push(_closed);
      },
   });

   assert.equal(result, true);
   assert.deepEqual(saveCalls, [{
      itinerary: resolvedItinerary,
      options: saveOptions,
   }]);
   assert.deepEqual(closeCalls, [_closed]);
   assert.deepEqual(saveCalls[Position.FIRST].itinerary, resolvedItinerary);
});
