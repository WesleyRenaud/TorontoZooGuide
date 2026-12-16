import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { DraftStorageHelper } from '../../../scripts/itinerary/draftStorageHelper.js';
import { DraftStore } from '../../../scripts/itinerary/draftStore.js';
import { RegionStorageStore } from '../../../scripts/itinerary/selectors/regionSelector/regionStorageStore.js';
import { RegionStore } from '../../../scripts/itinerary/selectors/regionSelector/regionStore.js';
import { StorageKeys } from '../../../scripts/itinerary/storageKeys.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { createLocalStorageMock } from '../helpers/localStorageMock.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN;

beforeEach(() => {
   globalThis.localStorage = createLocalStorageMock();
});

afterEach(() => {
   delete globalThis.localStorage;
});


test('Test_WriteItineraryAnimalDraft_TestAnimals_ExpectNormalizedSaved', () => {
   const originalMake = RegionStore.makeSelectedAnimal;
   RegionStore.makeSelectedAnimal = (animal) => (
      animal?.species
         ? { species: animal.species, id: animal.species }
         : null
   );
   const species = AFRICAN_LION;

   using cleanup = deferCleanup(() => {
      RegionStore.makeSelectedAnimal = originalMake;
   });

   DraftStorageHelper.writeItineraryAnimalDraft([
      { species },
      { name: 'skip' },
   ]);

   assert.deepEqual(DraftStore.loadArray(StorageKeys.ANIMALS_KEY), [
      { species, id: species },
   ]);
});


test('Test_PruneSelectedExhibitsWithoutAnimals_TestMissing_ExpectFiltered', () => {
   const keptExhibit = TestPlaces.exhibits.AFRICAN_RAINFOREST;
   const droppedExhibit = 'Malayan Woods';
   RegionStorageStore.saveSelectedNames(StorageKeys.SELECTED_EXHIBITS_KEY, [
      keptExhibit,
      droppedExhibit,
   ]);
   const originalExhibits = RegionStore.getExhibitNamesFromAnimals;
   RegionStore.getExhibitNamesFromAnimals = () => [keptExhibit];
   const animals = [{ species: AFRICAN_LION }];

   using cleanup = deferCleanup(() => {
      RegionStore.getExhibitNamesFromAnimals = originalExhibits;
   });

   DraftStorageHelper.pruneSelectedExhibitsWithoutAnimals(animals);

   assert.deepEqual(
      RegionStorageStore.loadSelectedNames(StorageKeys.SELECTED_EXHIBITS_KEY),
      [keptExhibit]
   );
});


test('Test_SyncSelectedExhibitsFromItinerary_TestArray_ExpectSaved', () => {
   const exhibit = CANADIAN_DOMAIN;
   const itinerary = { selectedExhibits: [exhibit] };

   DraftStorageHelper.syncSelectedExhibitsFromItinerary(itinerary);

   assert.deepEqual(
      RegionStorageStore.loadSelectedNames(StorageKeys.SELECTED_EXHIBITS_KEY),
      [exhibit]
   );
});


test('Test_SyncSelectedExhibitsFromItinerary_TestMissing_ExpectUnchanged', () => {
   const exhibit = CANADIAN_DOMAIN;
   DraftStorageHelper.syncSelectedExhibitsFromItinerary({
      selectedExhibits: [exhibit],
   });

   DraftStorageHelper.syncSelectedExhibitsFromItinerary({});

   assert.deepEqual(
      RegionStorageStore.loadSelectedNames(StorageKeys.SELECTED_EXHIBITS_KEY),
      [exhibit]
   );
});
