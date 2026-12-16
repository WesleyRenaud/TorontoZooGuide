import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryNormalizer } from '../../../scripts/itinerary/itineraryNormalizer.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

test('Test_NormalizeItinerary_TestWithConfig_ExpectActiveAndConfig', () => {
   const config = {
      eventTypes: ['lunch'],
      errorTypes: { SUCCESS: 'success' },
      suppressedErrorTypes: [],
   };
   const date = DATE_2026_06_15;
   const animal = { species: TestPlaces.animals.AMUR_TIGER, exhibit: TestPlaces.exhibits.TUNDRA_TREK };

   const normalized = ItineraryNormalizer.normalizeItinerary({
      date,
      animals: [animal],
      itineraryConfig: config,
   });

   assert.equal(normalized.itineraryConfig, config);
   assert.equal(normalized.isActive, true);
   assert.equal(ItineraryNormalizer.isItineraryEmpty(normalized), false);
});


test('Test_NormalizeItinerary_TestScheduledEvents_ExpectPreserved', () => {
   const date = DATE_2026_06_15;
   const event = { event_type: 'lunch', start_time: ZooClockTimeHelper.timeKeyString(12, 0), end_time: ZooClockTimeHelper.timeKeyString(12, 40) };

   const normalized = ItineraryNormalizer.normalizeItinerary({
      date,
      events: [event],
   });

   assert.deepEqual(normalized.events[Position.FIRST], event);
   assert.equal(ItineraryNormalizer.isItineraryEmpty(normalized), false);
});


test('Test_NormalizeItinerary_TestDateOnly_ExpectActiveSavedContent', () => {
   const date = DATE_2026_06_15;

   const normalized = ItineraryNormalizer.normalizeItinerary({ date });

   assert.equal(normalized.date, date);
   assert.equal(normalized.isActive, true);
   assert.equal(ItineraryNormalizer.isItineraryEmpty(normalized), false);
});


test('Test_NormalizeItinerary_TestMissingCollections_ExpectEmptyDefaults', () => {
   const source = {
      animals: 'not-an-array',
      attractions: null,
   };

   const normalized = ItineraryNormalizer.normalizeItinerary(source);

   assert.deepEqual(normalized.animals, []);
   assert.deepEqual(normalized.attractions, []);
   assert.deepEqual(normalized.events, []);
   assert.equal(normalized.itineraryConfig, null);
   assert.deepEqual(normalized.itineraryPath, {
      stops: [],
      legs: [],
      points: [],
   });
   assert.equal(normalized.isActive, false);
});
