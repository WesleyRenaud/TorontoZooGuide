import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItineraryWizardStore } from '../../../../scripts/itinerary/wizard/itineraryWizardStore.js';
import { ScheduleItemKeySeparator } from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { StorageKeys } from '../../../../scripts/itinerary/storageKeys.js';
import { createLocalStorageMock } from '../../helpers/localStorageMock.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const DATE_2026_06_20 = VisitDateValidator.isoDateString(2026, 6, 20);
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const RED_PANDA = TestPlaces.animals.RED_PANDA;
const _animalsKey = 'animals';

beforeEach(() => {
   globalThis.localStorage = createLocalStorageMock();
});

afterEach(() => {
   delete globalThis.localStorage;
});


test('Test_HasUnsavedChanges_TestFreshState_ExpectFalse', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: '',
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, false);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIsTrueAfterSelectingOnlyAVisit_ExpectOk', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: '',
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   const visitDate = DATE_2026_06_15;
   wizard.applyValidationResult(visitDate, null);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, true);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIsTrueWhenSelectionsDifferFromInitial_ExpectOk', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: '',
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   wizard.updateSelection(_animalsKey, [animal]);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, true);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIsFalseWhenAnimalsMatchSemanticallyAfter_ExpectOk', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [{ species, exhibit }],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.updateSelection(_animalsKey, [
      {
         species,
         exhibit,
         likelihood: 88,
         imageSrc: 'https://example.test/lion.png',
         id: [species, exhibit].join(ScheduleItemKeySeparator.VALUE),
      },
   ]);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, false);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIgnoresRevisitingTheSameVisitDateOn_ExpectOk', () => {
   const visitDate = DATE_2026_06_15;
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: visitDate,
      animals: [{ species: RED_PANDA, exhibit: EURASIA_WILDS }],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.applyValidationResult(visitDate, null);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, false);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIsTrueWhenOnlyTheVisitDate_ExpectOk', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [{ species: RED_PANDA, exhibit: EURASIA_WILDS }],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   const nextDate = DATE_2026_06_20;
   wizard.applyValidationResult(nextDate, null);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, true);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesStaysFalseAfterRevisitingDateAndAnimals_ExpectOk', () => {
   const visitDate = DATE_2026_06_15;
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: visitDate,
      animals: [{ species, exhibit }],
      attractions: [{ name: 'Carousel' }],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.applyValidationResult(visitDate, null);
   wizard.updateSelection(_animalsKey, [
      {
         species,
         exhibit,
         likelihood: 91,
         id: [species, exhibit].join(ScheduleItemKeySeparator.VALUE),
      },
   ]);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, false);
});


test('Test_ApplyValidationResult_TestApplyValidationResultWithNullValidatedDoesNotMarkItinerary_ExpectOk', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.applyValidationResult(DATE_2026_06_20, null);

   const pending = wizard.consumePendingValidation();

   assert.equal(pending.isEmptyItinerary, false);
});


test('Test_HasUnsavedChanges_TestHasUnsavedChangesIsTrueWhenClearingANonEmpty_ExpectOk', () => {
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.updateSelection(_animalsKey, []);

   const hasChanges = wizard.hasUnsavedChanges();

   assert.equal(hasChanges, true);
});


test('Test_Hydrates_TestHydratesAlsoTransportationAttractionsWhenOpeningWizardState_ExpectOk', () => {
   const transportationName = TestPlaces.transportation.ZOOMMOBILE;
   const transportation = { name: transportationName, added_as_attraction: true };
   const attraction = {
      name: transportationName,
      addedAsAttraction: true,
   };
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: VisitDateValidator.isoDateString(2026, 8, 17),
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
      transportations: [transportation],
   });

   assert.deepEqual(wizard.state.attractions, [attraction]);
   assert.deepEqual(wizard.state.transportations, []);
   assert.deepEqual(JSON.parse(localStorage.getItem(StorageKeys.ATTRACTIONS_KEY)), [attraction]);
});


test('Test_UpdateSelection_TestPreserveOnInvalidRejected_ExpectNoPersist', () => {
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [animal],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });

   wizard.updateSelection(_animalsKey, null, { preserveOnInvalid: true });

   assert.deepEqual(wizard.state.animals, [animal]);
});


test('Test_DiscardChanges_TestRestoresInitialDraft_ExpectOk', () => {
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: DATE_2026_06_15,
      animals: [animal],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
   wizard.updateSelection(_animalsKey, []);

   wizard.discardChanges();

   assert.equal(wizard.hasUnsavedChanges(), false);
   assert.deepEqual(wizard.state.animals, [animal]);
});


test('Test_UpdateVisitTimes_TestChangedTimes_ExpectUnsaved', () => {
   const visitDate = DATE_2026_06_15;
   const arrivalTime = ZooClockTimeHelper.displayString(10, 0);
   const departureTime = ZooClockTimeHelper.displayString(16, 0);
   const wizard = ItineraryWizardStore.createItineraryWizardState({
      date: visitDate,
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   });

   wizard.updateVisitTimes({ arrivalTime, departureTime });

   assert.equal(wizard.state.arrivalTime, arrivalTime);
   assert.equal(wizard.state.departureTime, departureTime);
   assert.equal(wizard.hasUnsavedChanges(), true);
});
