import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryNormalizerHelper } from '../../../scripts/itinerary/itineraryNormalizerHelper.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';


test('Test_NormalizeItinerarySource_TestMissing_ExpectEmptyCollections', () => {
   const source = null;

   const normalized = ItineraryNormalizerHelper.normalizeItinerarySource(source);

   assert.deepEqual(normalized, {
      date: undefined,
      arrivalTime: undefined,
      departureTime: undefined,
      selectedExhibits: undefined,
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
      transportations: [],
      transportationStations: [],
      events: [],
   });
});


test('Test_NormalizeItinerarySource_TestCollections_ExpectNormalizedItems', () => {
   const date = VisitDateValidator.isoDateString(2026, 9, 8);
   const arrivalTime = ZooClockTimeHelper.timeKeyString(9, 0);
   const departureTime = ZooClockTimeHelper.timeKeyString(17, 0);
   const exhibit = 'African Savanna';
   const species = TestPlaces.animals.AFRICAN_LION;
   const attraction = TestPlaces.attractions.CONSERVATION_CAROUSEL;
   const talkName = TestPlaces.talks.LION_TALK;
   const wildEncounter = TestPlaces.animals.RED_PANDA;
   const transportation = TestPlaces.transportation.ZOOMMOBILE;
   const station = 'Main Station';
   const eventType = 'arrival';
   const source = {
      date,
      arrivalTime,
      departureTime,
      selectedExhibits: [exhibit],
      animals: [{ species, exhibit }],
      attractions: [attraction],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [wildEncounter],
      transportations: [{ name: transportation }],
      transportationStations: [{ name: station }],
      events: [{ event_type: eventType }],
   };

   const normalized = ItineraryNormalizerHelper.normalizeItinerarySource(source);

   assert.equal(normalized.date, date);
   assert.equal(normalized.animals.length, source.animals.length);
   assert.equal(normalized.attractions[Position.FIRST], attraction);
   assert.equal(normalized.guardiansTalks[Position.FIRST].name, talkName);
});
