import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryDraftEqualityComparer } from '../../../scripts/itinerary/itineraryDraftEqualityComparer.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const GRANT_S_ZEBRA = "Grant's Zebra";
const TIME_09_00 = ZooClockTimeHelper.timeKeyString(9, 0);
const TIME_17_00 = ZooClockTimeHelper.timeKeyString(17, 0);

test('Test_AreDraftValuesEqual_TestSameNumber_ExpectTrue', () => {
   const value = 1;

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(value, value);

   assert.equal(equal, true);
});


test('Test_AreDraftValuesEqual_TestDifferentNumbers_ExpectFalse', () => {
   const left = 1;
   const right = 2;

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(left, right);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestSameArray_ExpectTrue', () => {
   const value = [AFRICAN_LION];

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(value, [...value]);

   assert.equal(equal, true);
});


test('Test_AreDraftValuesEqual_TestDifferentArray_ExpectFalse', () => {
   const left = [AFRICAN_LION];
   const right = [AMUR_TIGER];

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(left, right);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestDifferentArrayLength_ExpectFalse', () => {
   const left = [AFRICAN_LION];
   const right = [AFRICAN_LION, AMUR_TIGER];

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(left, right);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestArrayAndString_ExpectFalse', () => {
   const value = AFRICAN_LION;

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual([value], value);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestNullAndObject_ExpectFalse', () => {
   const left = null;
   const right = { a: 1 };

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(left, right);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestObjectAndNull_ExpectFalse', () => {
   const left = { a: 1 };
   const right = null;

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(left, right);

   assert.equal(equal, false);
});


test('Test_AreDraftValuesEqual_TestNumberAndString_ExpectFalse', () => {
   const value = 1;

   const equal = ItineraryDraftEqualityComparer.areDraftValuesEqual(value, String(value));

   assert.equal(equal, false);
});


test('Test_AreObjectsEqual_TestNested_ExpectTrue', () => {
   const left = { a: 1, b: { c: 2 } };
   const right = { a: 1, b: { c: 2 } };

   const equal = ItineraryDraftEqualityComparer.areObjectsEqual(left, right);

   assert.equal(equal, true);
});


test('Test_AreObjectsEqual_TestDifferentKeys_ExpectFalse', () => {
   const left = { a: 1 };
   const right = { a: 1, b: 2 };

   const equal = ItineraryDraftEqualityComparer.areObjectsEqual(left, right);

   assert.equal(equal, false);
});


test('Test_SortStringsForComparison_TestUnsorted_ExpectSorted', () => {
   const tiger = AMUR_TIGER;
   const lion = AFRICAN_LION;
   const values = [tiger, lion];

   const sorted = ItineraryDraftEqualityComparer.sortStringsForComparison(values);

   assert.deepEqual(sorted, [lion, tiger]);
});


test('Test_SortScheduledItemsForSaveComparison_TestUnsorted_ExpectSorted', () => {
   const zebra = { name: GRANT_S_ZEBRA };
   const lion = { name: AFRICAN_LION };
   const items = [zebra, lion];

   const sorted = ItineraryDraftEqualityComparer.sortScheduledItemsForSaveComparison(items);

   assert.deepEqual(sorted, [lion, zebra]);
});


test('Test_SortTransportationsForSaveComparison_TestUnsorted_ExpectSorted', () => {
   const zoomobile = { name: TestPlaces.transportation.ZOOMMOBILE };
   const boat = { name: 'Boat' };
   const items = [zoomobile, boat];

   const sorted = ItineraryDraftEqualityComparer.sortTransportationsForSaveComparison(items);

   assert.deepEqual(sorted, [boat, zoomobile]);
});


test('Test_SortAnimalsForSaveComparison_TestUnsorted_ExpectSorted', () => {
   const exhibit = AFRICA_SAVANNA;
   const zebra = { species: GRANT_S_ZEBRA, exhibit };
   const lion = { species: AFRICAN_LION, exhibit };
   const animals = [zebra, lion];

   const sorted = ItineraryDraftEqualityComparer.sortAnimalsForSaveComparison(animals);

   assert.deepEqual(sorted.map((animal) => animal.species), [lion.species, zebra.species]);
});


test('Test_AreItineraryDraftSaveItemSelectionsEqual_TestMatchingSaves_ExpectTrue', () => {
   const arrivalTime = TIME_09_00;
   const departureTime = TIME_17_00;
   const animal = { species: AFRICAN_LION, exhibit: 'African Savanna' };
   const attraction = TestPlaces.attractions.CONSERVATION_CAROUSEL;
   const transportation = { name: TestPlaces.transportation.ZOOMMOBILE };
   const talk = { name: TestPlaces.talks.LION_TALK };
   const wildEncounter = TestPlaces.animals.RED_PANDA;
   const left = {
      arrivalTime,
      departureTime,
      animals: [animal],
      attractions: [attraction],
      transportations: [transportation],
      guardiansTalks: [talk],
      wildEncounters: [wildEncounter],
   };
   const right = {
      arrivalTime,
      departureTime,
      animals: [animal],
      attractions: [attraction],
      transportations: [transportation],
      guardiansTalks: [talk],
      wildEncounters: [wildEncounter],
   };

   const equal = ItineraryDraftEqualityComparer.areItineraryDraftSaveItemSelectionsEqual(left, right);

   assert.equal(equal, true);
});


test('Test_AreItineraryDraftSaveItemSelectionsEqual_TestDifferentArrival_ExpectFalse', () => {
   const base = {
      arrivalTime: TIME_09_00,
      departureTime: TIME_17_00,
      animals: [],
      attractions: [],
      transportations: [],
      guardiansTalks: [],
      wildEncounters: [],
   };
   const changedArrival = ZooClockTimeHelper.timeKeyString(10, 0);

   const equal = ItineraryDraftEqualityComparer.areItineraryDraftSaveItemSelectionsEqual(
      base,
      { ...base, arrivalTime: changedArrival }
   );

   assert.equal(equal, false);
});


test('Test_AreItineraryDraftSaveItemSelectionsEqual_TestDifferentDeparture_ExpectFalse', () => {
   const base = {
      arrivalTime: TIME_09_00,
      departureTime: TIME_17_00,
      animals: [],
      attractions: [],
      transportations: [],
      guardiansTalks: [],
      wildEncounters: [],
   };
   const changedDeparture = ZooClockTimeHelper.timeKeyString(18, 0);

   const equal = ItineraryDraftEqualityComparer.areItineraryDraftSaveItemSelectionsEqual(
      base,
      { ...base, departureTime: changedDeparture }
   );

   assert.equal(equal, false);
});


test('Test_AreItineraryDraftSaveItemSelectionsEqual_TestDifferentAnimals_ExpectFalse', () => {
   const base = {
      arrivalTime: TIME_09_00,
      departureTime: TIME_17_00,
      animals: [],
      attractions: [],
      transportations: [],
      guardiansTalks: [],
      wildEncounters: [],
   };
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };

   const equal = ItineraryDraftEqualityComparer.areItineraryDraftSaveItemSelectionsEqual(
      { ...base, animals: [animal] },
      base
   );

   assert.equal(equal, false);
});
