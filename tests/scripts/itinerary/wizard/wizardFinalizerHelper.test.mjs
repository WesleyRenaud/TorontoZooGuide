import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItineraryCardModal } from '../../../../scripts/itinerary/itineraryCardModal.js';
import { ItineraryShape } from '../../../../scripts/itinerary/itineraryShape.js';
import { RegionStorageStore } from '../../../../scripts/itinerary/selectors/regionSelector/regionStorageStore.js';
import { WizardFinalizerHelper } from '../../../../scripts/itinerary/wizard/wizardFinalizerHelper.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

installDomTestHooks();


test('Test_ClearWizardMount_TestChildren_ExpectCleared', () => {
   const mountEl = document.createElement('div');
   mountEl.appendChild(document.createElement('span'));

   WizardFinalizerHelper.clearWizardMount(mountEl);

   assert.equal(mountEl.children.length, 0);
});


test('Test_ClearWizardMount_TestOpenCard_ExpectModalReleased', () => {
   const originalRelease = ItineraryCardModal.release;
   const mountEl = document.createElement('div');
   let releaseCount = 0;

   ItineraryCardModal.release = () => {
      releaseCount += 1;
   };

   using cleanup = deferCleanup(() => {
      ItineraryCardModal.release = originalRelease;
   });

   WizardFinalizerHelper.clearWizardMount(mountEl);

   assert.equal(releaseCount, 1);
});


test('Test_ClearWizardMount_TestNull_ExpectNoOp', () => {
   const mountEl = null;

   assert.doesNotThrow(() => {
      WizardFinalizerHelper.clearWizardMount(mountEl);
   });
});


test('Test_CreateFinalItineraryDraft_TestNormalize_ExpectNormalized', () => {
   const animal = { species: TestPlaces.animals.AFRICAN_LION };
   const source = { animals: [animal] };
   const normalize = (value) => ({ ...value, normalized: true });

   const draft = WizardFinalizerHelper.createFinalItineraryDraft(source, normalize);

   assert.deepEqual(draft, {
      animals: [animal],
      normalized: true,
   });
});


test('Test_CreateFinalItineraryDraft_TestDefaultNormalizer_ExpectNormalized', () => {
   const original = ItineraryShape.normalizeItineraryDraft;
   ItineraryShape.normalizeItineraryDraft = (value) => ({ ...value, viaDefault: true });
   const date = DATE_2026_06_15;
   const source = { date };

   using cleanup = deferCleanup(() => {
      ItineraryShape.normalizeItineraryDraft = original;
   });

   const draft = WizardFinalizerHelper.createFinalItineraryDraft(source);

   assert.deepEqual(draft, { date, viaDefault: true });
});


test('Test_SaveFinalItinerary_TestOptions_ExpectSaverCalled', () => {
   const calls = [];
   const finalItinerary = { date: DATE_2026_06_15 };
   const selectedExhibits = [TestPlaces.exhibits.AFRICAN_RAINFOREST];
   const originalLoad = RegionStorageStore.loadSelectedNames;
   RegionStorageStore.loadSelectedNames = () => selectedExhibits;
   const saved = 'saved';
   const options = { overridingConflictingGuardiansTalks: true };
   const saveItinerary = (itinerary, nextOptions) => {
      calls.push({ itinerary, options: nextOptions });
      return saved;
   };

   using cleanup = deferCleanup(() => {
      RegionStorageStore.loadSelectedNames = originalLoad;
   });

   const result = WizardFinalizerHelper.saveFinalItinerary(
      finalItinerary,
      options,
      saveItinerary
   );

   assert.equal(result, saved);
   assert.equal(calls.length, 1);
   assert.equal(calls[Position.FIRST].itinerary, finalItinerary);
   assert.equal(
      calls[Position.FIRST].options.overridingConflictingGuardiansTalks,
      options.overridingConflictingGuardiansTalks
   );
   assert.deepEqual(calls[Position.FIRST].options.selectedExhibits, selectedExhibits);
   assert.equal(calls[Position.FIRST].options.confirmingShortVisit, false);
   assert.equal(calls[Position.FIRST].options.confirmingEarlyAdmission, false);
});


test('Test_SaveFinalItinerary_TestVisitTimeConfirmations_ExpectFlags', () => {
   const calls = [];
   const finalItinerary = { date: DATE_2026_06_15 };
   const originalLoad = RegionStorageStore.loadSelectedNames;
   RegionStorageStore.loadSelectedNames = () => [];
   const confirmingShortVisit = true;
   const confirmingEarlyAdmission = true;
   const saveItinerary = (itinerary, nextOptions) => {
      calls.push({ itinerary, options: nextOptions });
      return itinerary;
   };

   using cleanup = deferCleanup(() => {
      RegionStorageStore.loadSelectedNames = originalLoad;
   });

   WizardFinalizerHelper.saveFinalItinerary(
      finalItinerary,
      { confirmingShortVisit, confirmingEarlyAdmission },
      saveItinerary
   );

   assert.equal(calls[Position.FIRST].options.confirmingShortVisit, confirmingShortVisit);
   assert.equal(
      calls[Position.FIRST].options.confirmingEarlyAdmission,
      confirmingEarlyAdmission
   );
});
