import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryShape } from '../../../scripts/itinerary/itineraryShape.js';
import { WildEncounterScheduleItemKey } from '../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const DATE_2026_08_17 = VisitDateValidator.isoDateString(2026, 8, 17);
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;
const TIME_09_30 = ZooClockTimeHelper.timeKeyString(9, 30);
const TIME_12_00 = ZooClockTimeHelper.timeKeyString(12, 0);
const TIME_12_40 = ZooClockTimeHelper.timeKeyString(12, 40);
const TIME_13_00 = ZooClockTimeHelper.timeKeyString(13, 0);
const TIME_13_45 = ZooClockTimeHelper.timeKeyString(13, 45);
const TIME_14_00 = ZooClockTimeHelper.timeKeyString(14, 0);
const TIME_17_00 = ZooClockTimeHelper.timeKeyString(17, 0);
const ZOO_SHUTTLE = 'Zoo Shuttle';

test('Test_CreateEmptyItineraryDraft_TestDefault_ExpectEmptyShape', () => {
   const emptyDraft = ItineraryShape.createEmptyItineraryDraft();

   assert.deepEqual(emptyDraft, {
      date: '',
      arrivalTime: '',
      departureTime: '',
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
      transportations: [],
      transportationStations: [],
      events: [],
   });
});


test('Test_NormalizeItineraryDraft_TestMixedInput_ExpectNormalizedShape', () => {
   const date = DATE_2026_06_15;
   const arrivalTime = TIME_09_30;
   const departureTime = TIME_17_00;
   const animals = [{ species: AFRICAN_LION }];
   const guardiansTalks = [{ name: AMUR_TIGER }];
   const draft = {
      date,
      arrivalTime,
      departureTime,
      animals,
      attractions: CONSERVATION_CAROUSEL,
      guardiansTalks,
      wildEncounters: null,
   };

   const normalized = ItineraryShape.normalizeItineraryDraft(draft);

   assert.equal(normalized.date, date);
   assert.equal(normalized.arrivalTime, arrivalTime);
   assert.equal(normalized.departureTime, departureTime);
   assert.equal(normalized.animals, animals);
   assert.deepEqual(normalized.attractions, []);
   assert.equal(normalized.guardiansTalks, guardiansTalks);
   assert.deepEqual(normalized.wildEncounters, []);
   assert.deepEqual(normalized.transportations, []);
   assert.deepEqual(normalized.transportationStations, []);
   assert.deepEqual(normalized.events, []);
});


test('Test_NormalizeItineraryDraft_TestEvents_ExpectPreserved', () => {
   const event = { event_type: 'lunch', start_time: TIME_12_00, end_time: TIME_12_40 };

   const normalized = ItineraryShape.normalizeItineraryDraft({
      events: [event],
   });

   assert.equal(normalized.date, '');
   assert.equal(normalized.arrivalTime, '');
   assert.equal(normalized.departureTime, '');
   assert.deepEqual(normalized.animals, []);
   assert.deepEqual(normalized.attractions, []);
   assert.deepEqual(normalized.guardiansTalks, []);
   assert.deepEqual(normalized.wildEncounters, []);
   assert.deepEqual(normalized.transportations, []);
   assert.deepEqual(normalized.transportationStations, []);
   assert.deepEqual(normalized.events[Position.FIRST], event);
});


test('Test_CloneItineraryDraft_TestArrayFields_ExpectIndependentCopy', () => {
   const species = AFRICAN_LION;
   const animals = [{ species }];
   const draft = {
      date: DATE_2026_06_15,
      animals,
      attractions: [{ name: CONSERVATION_CAROUSEL }],
      guardiansTalks: [],
      wildEncounters: [{ name: AFRICAN_RAINFOREST }],
   };

   const clone = ItineraryShape.cloneItineraryDraft(draft);
   clone.animals.push({ species: AMUR_TIGER });

   assert.notEqual(clone.animals, draft.animals);
   assert.deepEqual(draft.animals, animals);
});


test('Test_AreItineraryDraftsSemanticallyEqual_TestMetadataDifference_ExpectEqual', () => {
   const date = DATE_2026_06_15;
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const left = {
      date,
      animals: [
         { species, exhibit, likelihood: 90, imageSrc: '/a.png' },
      ],
   };
   const right = {
      date,
      animals: [
         { species, exhibit, likelihood: 5 },
      ],
   };

   const areEqual = ItineraryShape.areItineraryDraftsSemanticallyEqual(left, right);

   assert.equal(areEqual, true);
});


test('Test_AreItineraryDraftsSemanticallyEqual_TestOrderDifference_ExpectEqual', () => {
   const date = DATE_2026_06_15;
   const tiger = { species: AMUR_TIGER, exhibit: 'Eurasia' };
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const left = { date, animals: [tiger, lion] };
   const right = { date, animals: [lion, tiger] };

   const areEqual = ItineraryShape.areItineraryDraftsSemanticallyEqual(left, right);

   assert.equal(areEqual, true);
});


test('Test_AreItineraryDraftsSemanticallyEqual_TestDifferentDates_ExpectNotEqual', () => {
   const animal = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const left = { date: DATE_2026_06_15, animals: [animal] };
   const right = { date: VisitDateValidator.isoDateString(2026, 6, 16), animals: [animal] };

   const areEqual = ItineraryShape.areItineraryDraftsSemanticallyEqual(left, right);

   assert.equal(areEqual, false);
});


test('Test_IsItineraryEmptyDraft_TestDateOnly_ExpectNonEmpty', () => {
   const date = DATE_2026_06_15;

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ date });

   assert.equal(isEmpty, false);
});


test('Test_IsItineraryEmptyDraft_TestArrivalTime_ExpectNonEmpty', () => {
   const date = DATE_2026_06_15;
   const arrivalTime = TIME_09_30;

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ date, arrivalTime });

   assert.equal(isEmpty, false);
});


test('Test_IsItineraryEmptyDraft_TestWildEncounters_ExpectNonEmpty', () => {
   const date = DATE_2026_06_15;
   const wildEncounters = [{ name: AFRICAN_RAINFOREST }];

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ date, wildEncounters });

   assert.equal(isEmpty, false);
});


test('Test_IsItineraryEmptyDraft_TestEvents_ExpectNonEmpty', () => {
   const date = DATE_2026_06_15;
   const events = [{ event_type: 'lunch', start_time: TIME_12_00, end_time: TIME_12_40 }];

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ date, events });

   assert.equal(isEmpty, false);
});


test('Test_IsItineraryEmptyDraft_TestAddedAsAttractionTransportation_ExpectNonEmpty', () => {
   const transportations = [{ name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: true }];

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ transportations });

   assert.equal(isEmpty, false);
});


test('Test_HasSavedItineraryContent_TestDateOnly_ExpectTrue', () => {
   const date = DATE_2026_06_15;

   const hasContent = ItineraryShape.hasSavedItineraryContent({ date });

   assert.equal(hasContent, true);
});


test('Test_IsItineraryCompletelyUnset_TestDateOnly_ExpectFalse', () => {
   const date = DATE_2026_06_15;

   const isUnset = ItineraryShape.isItineraryCompletelyUnset({ date });

   assert.equal(isUnset, false);
});


test('Test_IsItineraryCompletelyUnset_TestNull_ExpectTrue', () => {
   const draft = null;

   const isUnset = ItineraryShape.isItineraryCompletelyUnset(draft);

   assert.equal(isUnset, true);
});


test('Test_IsItineraryCompletelyUnset_TestEmptyObject_ExpectTrue', () => {
   const draft = {};

   const isUnset = ItineraryShape.isItineraryCompletelyUnset(draft);

   assert.equal(isUnset, true);
});


test('Test_IsItineraryEmptyDraft_TestAnimals_ExpectNonEmpty', () => {
   const date = DATE_2026_06_15;
   const animals = [{ species: 'Tiger', exhibit: 'Savanna' }];

   const isEmpty = ItineraryShape.isItineraryEmptyDraft({ date, animals });

   assert.equal(isEmpty, false);
});


test('Test_ToSetItineraryPayload_TestCanonicalShapes_ExpectSaveApiShape', () => {
   const date = DATE_2026_06_15;
   const africanLion = AFRICAN_LION;
   const africaSavanna = AFRICA_SAVANNA;
   const masaiGiraffe = MASAI_GIRAFFE;
   const giraffeHouse = TestPlaces.exhibits.GIRAFFE_HOUSE;
   const conservationCarousel = CONSERVATION_CAROUSEL;
   const greenhouse = 'Greenhouse';
   const rainforest = AFRICAN_RAINFOREST;
   const startTime = TIME_14_00;

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      animals: [
         { species: africanLion, exhibit: africaSavanna, likelihood: 90 },
         { species: '  ', exhibit: africaSavanna },
         {
            species: ` ${masaiGiraffe} `,
            exhibit: africaSavanna,
            enclosure_name: ` ${giraffeHouse} `,
         },
      ],
      attractions: [{ name: conservationCarousel }, greenhouse],
      guardiansTalks: [{ name: africanLion, type: 'guardiansTalk' }],
      wildEncounters: [{ name: rainforest, start_time: startTime }],
   });

   assert.equal(payload.date, date);
   assert.equal(payload.arrivalTime, '');
   assert.equal(payload.departureTime, '');
   assert.deepEqual(payload.animals, [
      { species: africanLion, exhibit: africaSavanna },
      {
         species: masaiGiraffe,
         exhibit: africaSavanna,
         enclosure_name: giraffeHouse,
      },
   ]);
   assert.deepEqual(payload.attractions, [conservationCarousel, greenhouse]);
   assert.deepEqual(payload.transportations, []);
   assert.deepEqual(payload.guardiansTalks, [{
      name: africanLion,
      location: '',
      enclosure_name: '',
      start_time: null,
      end_time: null,
   }]);
   assert.deepEqual(
      payload.wildEncounters,
      [new WildEncounterScheduleItemKey(rainforest, startTime).toWire()]
   );
});


test('Test_HydrateWizardDraftFromSavedItinerary_TestAddedAsAttraction_ExpectMovedToAttractions', () => {
   const date = DATE_2026_08_17;
   const zoomobile = 'Zoomobile';
   const zooShuttle = ZOO_SHUTTLE;

   const hydrated = ItineraryShape.hydrateWizardDraftFromSavedItinerary({
      date,
      attractions: [],
      transportations: [
         { name: zoomobile, added_as_attraction: true },
         { name: zooShuttle, added_as_attraction: false },
      ],
   });

   assert.equal(hydrated.date, date);
   assert.deepEqual(hydrated.attractions, [{ name: zoomobile, addedAsAttraction: true }]);
   assert.deepEqual(hydrated.transportations, [{ name: zooShuttle, added_as_attraction: false }]);
});


test('Test_HydrateWizardDraftFromSavedItinerary_TestTransportationOnlyAnimals_ExpectStripped', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const giraffe = {
      species: MASAI_GIRAFFE,
      exhibit: AFRICA_SAVANNA,
      enclosure_name: 'Outdoor',
      added_by_transportation: true,
   };

   const hydrated = ItineraryShape.hydrateWizardDraftFromSavedItinerary({
      animals: [lion, giraffe],
   });

   assert.deepEqual(hydrated.animals, [lion]);
});


test('Test_ToSetItineraryPayload_TestTransportationOnlyAnimals_ExpectOmitted', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const giraffe = {
      species: MASAI_GIRAFFE,
      exhibit: AFRICA_SAVANNA,
      enclosure_name: 'Outdoor',
      added_by_transportation: true,
   };

   const payload = ItineraryShape.toSetItineraryPayload({
      animals: [lion, giraffe],
   });

   assert.deepEqual(payload.animals, [lion]);
});


test('Test_HydrateWizardDraftFromSavedItinerary_TestBlankOrDuplicateAttractionNames_ExpectSkipped', () => {
   const zoomobile = { name: 'Zoomobile' };

   const hydrated = ItineraryShape.hydrateWizardDraftFromSavedItinerary({
      attractions: [zoomobile],
      transportations: [
         { name: ' ', added_as_attraction: true },
         { name: zoomobile.name, added_as_attraction: true },
      ],
   });

   assert.deepEqual(hydrated.attractions, [zoomobile]);
});


test('Test_ToSetItineraryPayload_TestSameNameRoles_ExpectBothKept', () => {
   const date = DATE_2026_08_17;
   const name = 'Zoomobile';

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      attractions: [{ name, addedAsAttraction: true }],
      transportations: [{ name, addedAsAttraction: false }],
   });

   assert.deepEqual(payload.transportations, [
      { name, added_as_attraction: false },
      { name, added_as_attraction: true },
   ]);
});


test('Test_ToSetItineraryPayload_TestSavedAddedAsAttraction_ExpectPreserved', () => {
   const date = DATE_2026_08_17;
   const name = 'Zoomobile';
   const addedAsAttraction = true;

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      animals: [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }],
      transportations: [{ name, added_as_attraction: addedAsAttraction }],
   });

   assert.deepEqual(payload.transportations, [{
      name,
      added_as_attraction: addedAsAttraction,
   }]);
});


test('Test_ToSetItineraryPayload_TestAlsoTransportationAttractions_ExpectMoved', () => {
   const date = DATE_2026_06_15;
   const conservationCarousel = CONSERVATION_CAROUSEL;
   const zoomobile = 'Zoomobile';
   const zooShuttle = ZOO_SHUTTLE;

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      attractions: [
         { name: conservationCarousel },
         { name: zoomobile, addedAsAttraction: true },
      ],
      transportations: [
         { name: zooShuttle, addedAsAttraction: false },
      ],
   });

   assert.equal(payload.date, date);
   assert.deepEqual(payload.attractions, [conservationCarousel]);
   assert.deepEqual(payload.transportations, [
      { name: zooShuttle, added_as_attraction: false },
      { name: zoomobile, added_as_attraction: true },
   ]);
});


test('Test_ToSetItineraryPayload_TestWildEncounters_ExpectWireStrings', () => {
   const date = DATE_2026_06_15;
   const name = 'Kangaroo';
   const startTime = TIME_13_00;
   const endTime = TIME_13_45;

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      wildEncounters: [{
         name,
         start_time: startTime,
         end_time: endTime,
      }],
   });

   assert.deepEqual(
      payload.wildEncounters,
      [new WildEncounterScheduleItemKey(name, startTime, endTime).toWire()]
   );
});


test('Test_ToSetItineraryPayload_TestScheduleTimes_ExpectPreserved', () => {
   const date = DATE_2026_06_15;
   const arrivalTime = TIME_09_30;
   const departureTime = TIME_17_00;
   const talkName = AFRICAN_LION;
   const talkStart = TIME_13_45;
   const talkEnd = TIME_14_00;
   const encounterName = 'Grizzly Bear';
   const encounterStart = TIME_13_00;

   const payload = ItineraryShape.toSetItineraryPayload({
      date,
      arrivalTime,
      departureTime,
      animals: [],
      attractions: [],
      guardiansTalks: [{
         name: talkName,
         start_time: talkStart,
         end_time: talkEnd,
      }],
      wildEncounters: [{
         name: encounterName,
         start_time: encounterStart,
      }],
   });

   assert.equal(payload.date, date);
   assert.equal(payload.arrivalTime, arrivalTime);
   assert.equal(payload.departureTime, departureTime);
   assert.deepEqual(payload.animals, []);
   assert.deepEqual(payload.attractions, []);
   assert.deepEqual(payload.transportations, []);
   assert.deepEqual(payload.guardiansTalks, [{
      name: talkName,
      location: '',
      enclosure_name: '',
      start_time: talkStart,
      end_time: talkEnd,
   }]);
   assert.deepEqual(
      payload.wildEncounters,
      [new WildEncounterScheduleItemKey(encounterName, encounterStart).toWire()]
   );
});
