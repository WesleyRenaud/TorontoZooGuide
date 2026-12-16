import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { StorageKeys } from '../../../scripts/itinerary/storageKeys.js';
import { DraftStore } from '../../../scripts/itinerary/draftStore.js';
import { ScheduleItemKeySeparator } from '../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { createLocalStorageMock } from '../helpers/localStorageMock.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

function _toLocalISODate(date) {
   const year = date.getFullYear();
   const month = String(date.getMonth() + 1).padStart(2, '0');
   const day = String(date.getDate()).padStart(2, '0');
   return `${year}-${month}-${day}`;
}

beforeEach(() => {
   globalThis.localStorage = createLocalStorageMock();
});

afterEach(() => {
   delete globalThis.localStorage;
});


test('Test_SafeParseJSON_TestValidJson_ExpectParsed', () => {
   const name = 'Zootique';
   const raw = JSON.stringify({ name });

   const parsed = DraftStore.safeParseJSON(raw, {});

   assert.equal(parsed.name, name);
});


test('Test_SafeParseJSON_TestMalformed_ExpectFallback', () => {
   const fallback = [];

   const parsed = DraftStore.safeParseJSON('{bad json', fallback);

   assert.equal(parsed, fallback);
});


test('Test_WriteStoredItineraryDraft_TestDraft_ExpectPersisted', () => {
   const date = DATE_2026_06_15;
   const animals = [{ species: AFRICAN_LION }];
   const attractions = [{ name: 'Conservation Carousel' }];
   const guardiansTalks = [{ name: AMUR_TIGER }];
   const wildEncounters = [{ name: 'African Rainforest' }];
   const draft = {
      date,
      animals,
      attractions,
      guardiansTalks,
      wildEncounters,
   };

   DraftStore.writeStoredItineraryDraft(draft);

   assert.equal(localStorage.getItem(StorageKeys.DATE_KEY), date);
   assert.deepEqual(DraftStore.loadArray(StorageKeys.ANIMALS_KEY), animals);
   assert.deepEqual(DraftStore.loadArray(StorageKeys.ATTRACTIONS_KEY), attractions);
   assert.deepEqual(DraftStore.loadArray(StorageKeys.GUARDIANS_KEY), guardiansTalks);
   assert.deepEqual(DraftStore.loadArray(StorageKeys.WILD_KEY), wildEncounters);
});


test('Test_ClearItineraryDraftStorage_TestOptionalSelections_ExpectCleared', () => {
   const date = DATE_2026_06_15;
   const africaSavanna = AFRICA_SAVANNA;
   DraftStore.writeStoredItineraryDraft({
      date,
      animals: [{ species: AFRICAN_LION }],
   });
   localStorage.setItem(StorageKeys.SELECTED_EXHIBITS_KEY, JSON.stringify([africaSavanna]));

   DraftStore.clearItineraryDraftStorage({ includeSelections: false });

   assert.equal(localStorage.getItem(StorageKeys.DATE_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.ANIMALS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.ATTRACTIONS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.GUARDIANS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.WILD_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.TRANSPORTATIONS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY), JSON.stringify([africaSavanna]));
});


test('Test_SyncItineraryAnimalDraftFromItinerary_TestAnimalsOnly_ExpectNoInventedExhibits', () => {
   const animals = [
      { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA },
      { species: AMUR_TIGER, exhibit: 'Eurasia Wilds' },
   ];

   DraftStore.syncItineraryAnimalDraftFromItinerary({ animals });

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY));
   assert.equal(storedAnimals.length, animals.length);
   assert.equal(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY), null);
});


test('Test_SyncItineraryAnimalDraftFromItinerary_TestExistingExhibits_ExpectPreserved', () => {
   const africaSavanna = AFRICA_SAVANNA;
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([africaSavanna])
   );

   DraftStore.syncItineraryAnimalDraftFromItinerary({
      animals: [
         { species: AFRICAN_LION, exhibit: africaSavanna },
         { species: 'Cheetah', exhibit: africaSavanna },
      ],
   });

   const selectedExhibits = JSON.parse(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY));
   assert.deepEqual(selectedExhibits, [africaSavanna]);
});


test('Test_RemoveAnimalFromItineraryAnimalDraft_TestRemainingAnimals_ExpectExhibitKept', () => {
   const africaSavanna = AFRICA_SAVANNA;
   const africanLion = { species: AFRICAN_LION, exhibit: africaSavanna };
   const watusiCattle = { species: 'Watusi Cattle', exhibit: africaSavanna };
   localStorage.setItem(
      StorageKeys.ANIMALS_KEY,
      JSON.stringify([africanLion, watusiCattle])
   );
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([africaSavanna])
   );

   DraftStore.removeAnimalFromItineraryAnimalDraft(
      'animals',
      [watusiCattle.species, africaSavanna].join(ScheduleItemKeySeparator.VALUE)
   );

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY)).map((animal) => ({
      species: animal.species,
      exhibit: animal.exhibit,
   }));
   const selectedExhibits = JSON.parse(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY));
   assert.deepEqual(storedAnimals, [africanLion]);
   assert.deepEqual(selectedExhibits, [africaSavanna]);
});


test('Test_RemoveAnimalFromItineraryAnimalDraft_TestLastAnimal_ExpectExhibitDropped', () => {
   const africaSavanna = AFRICA_SAVANNA;
   const africanPenguin = { species: AFRICAN_PENGUIN, exhibit: africaSavanna };
   localStorage.setItem(
      StorageKeys.ANIMALS_KEY,
      JSON.stringify([africanPenguin])
   );
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([africaSavanna])
   );

   DraftStore.removeAnimalFromItineraryAnimalDraft(
      'animals',
      [africanPenguin.species, africaSavanna].join(ScheduleItemKeySeparator.VALUE)
   );

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY));
   const selectedExhibits = JSON.parse(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY));
   assert.deepEqual(storedAnimals, []);
   assert.deepEqual(selectedExhibits, []);
});


test('Test_RemoveAnimalFromItineraryAnimalDraft_TestNonAnimalKind_ExpectIgnored', () => {
   const animals = [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }];
   localStorage.setItem(StorageKeys.ANIMALS_KEY, JSON.stringify(animals));

   DraftStore.removeAnimalFromItineraryAnimalDraft(
      'events',
      `Lunch${ScheduleItemKeySeparator.VALUE}`
   );

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY));
   assert.equal(storedAnimals.length, animals.length);
});


test('Test_RemoveAnimalFromItineraryAnimalDraft_TestEmptyKey_ExpectIgnored', () => {
   const animals = [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }];
   localStorage.setItem(StorageKeys.ANIMALS_KEY, JSON.stringify(animals));

   DraftStore.removeAnimalFromItineraryAnimalDraft('animals', '');

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY));
   assert.equal(storedAnimals.length, animals.length);
});


test('Test_SyncItineraryAnimalDraftFromItinerary_TestRemovedKeys_ExpectCleared', () => {
   const penguin = { species: AFRICAN_PENGUIN, exhibit: AFRICA_SAVANNA };
   localStorage.setItem(
      StorageKeys.REMOVED_ANIMALS_KEY,
      JSON.stringify([
         [penguin.species.toLowerCase(), penguin.exhibit.toLowerCase()]
            .join(ScheduleItemKeySeparator.VALUE),
      ])
   );

   DraftStore.syncItineraryAnimalDraftFromItinerary({
      animals: [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }],
   });

   const removedAnimals = JSON.parse(localStorage.getItem(StorageKeys.REMOVED_ANIMALS_KEY));
   assert.deepEqual(removedAnimals, []);
});


test('Test_SetStoredItineraryDate_TestDate_ExpectPersisted', () => {
   const date = DATE_2026_06_15;

   DraftStore.setStoredItineraryDate(date);

   assert.equal(localStorage.getItem(StorageKeys.DATE_KEY), date);
});


test('Test_SetStoredItineraryDate_TestEmpty_ExpectRemoved', () => {
   const date = DATE_2026_06_15;
   DraftStore.setStoredItineraryDate(date);

   DraftStore.setStoredItineraryDate('');

   assert.equal(localStorage.getItem(StorageKeys.DATE_KEY), null);
});


test('Test_ClearItinerarySelectionStorage_TestKeys_ExpectCleared', () => {
   const africa = 'Africa';
   const date = DATE_2026_06_15;
   localStorage.setItem(StorageKeys.SELECTED_EXHIBITS_KEY, JSON.stringify([africa]));
   localStorage.setItem(StorageKeys.SELECTED_REGIONS_KEY, JSON.stringify([africa]));
   localStorage.setItem(StorageKeys.REMOVED_ANIMALS_KEY, JSON.stringify(['lion']));
   localStorage.setItem(StorageKeys.DATE_KEY, date);

   DraftStore.clearItinerarySelectionStorage();

   assert.equal(localStorage.getItem(StorageKeys.SELECTED_EXHIBITS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.SELECTED_REGIONS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.REMOVED_ANIMALS_KEY), null);
   assert.equal(localStorage.getItem(StorageKeys.DATE_KEY), date);
});


test('Test_RemoveAnimalFromItineraryAnimalDraft_TestUnparseableKey_ExpectIgnored', () => {
   const animals = [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }];
   localStorage.setItem(StorageKeys.ANIMALS_KEY, JSON.stringify(animals));

   DraftStore.removeAnimalFromItineraryAnimalDraft(
      'animals',
      `${ScheduleItemKeySeparator.VALUE}${animals[Position.FIRST].exhibit}`
   );

   const storedAnimals = JSON.parse(localStorage.getItem(StorageKeys.ANIMALS_KEY));
   assert.equal(storedAnimals.length, animals.length);
});
