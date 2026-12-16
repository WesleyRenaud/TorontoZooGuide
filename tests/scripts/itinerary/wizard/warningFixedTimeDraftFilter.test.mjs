import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { WarningFixedTimeDraftFilter } from '../../../../scripts/itinerary/wizard/warningFixedTimeDraftFilter.js';
import { ItineraryItemFormatter } from '../../../../scripts/itinerary/panel/itineraryItemFormatter.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);

test('Test_FixedTimeOccurrenceKey_TestNameAndTime_ExpectKey', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const name = TestPlaces.animals.AMUR_TIGER;
   const startTime = TIME_11_00_AM;
   ItineraryItemFormatter.formatClockTime = () => startTime;

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const key = WarningFixedTimeDraftFilter.fixedTimeOccurrenceKey({
      name,
      start_time: startTime,
   });

   assert.equal(key, `${name.toLowerCase()}${String.fromCharCode(0)}${startTime}`);
});


test('Test_FixedTimeOccurrenceKey_TestEmptyName_ExpectEmpty', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const startTime = TIME_11_00_AM;
   ItineraryItemFormatter.formatClockTime = () => startTime;

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const key = WarningFixedTimeDraftFilter.fixedTimeOccurrenceKey({ name: '' });

   assert.equal(key, '');
});


test('Test_FixedTimeOccurrenceKey_TestMissingTime_ExpectNameKey', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   ItineraryItemFormatter.formatClockTime = () => '';
   const name = 'Lion Talk';

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const key = WarningFixedTimeDraftFilter.fixedTimeOccurrenceKey({ name });

   assert.equal(key, `name:${name.toLowerCase()}`);
});


test('Test_RejectedOccurrenceKeys_TestFilter_ExpectRejected', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const startTime = TIME_1_00_PM;
   const name = MASAI_GIRAFFE;
   ItineraryItemFormatter.formatClockTime = () => startTime;
   const items = [
      { name, start_time: startTime, item_type: 'wild' },
      { name: 'Skip', item_type: 'other' },
   ];

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const rejected = WarningFixedTimeDraftFilter.rejectedOccurrenceKeys(
      items,
      (item) => item.item_type === 'wild'
   );

   assert.equal(rejected.has(`${name.toLowerCase()}${String.fromCharCode(0)}${startTime}`), true);
});


test('Test_KeepDraftItem_TestRejected_ExpectFalse', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const startTime = TIME_1_00_PM;
   const name = MASAI_GIRAFFE;
   ItineraryItemFormatter.formatClockTime = () => startTime;
   const items = [
      { name, start_time: startTime, item_type: 'wild' },
      { name: 'Skip', item_type: 'other' },
   ];

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const rejected = WarningFixedTimeDraftFilter.rejectedOccurrenceKeys(
      items,
      (item) => item.item_type === 'wild'
   );
   const keep = WarningFixedTimeDraftFilter.keepDraftItem(
      { name, start_time: startTime },
      rejected
   );

   assert.equal(keep, false);
});


test('Test_KeepDraftItem_TestOtherTalk_ExpectTrue', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const startTime = TIME_1_00_PM;
   const name = MASAI_GIRAFFE;
   ItineraryItemFormatter.formatClockTime = () => startTime;
   const items = [
      { name, start_time: startTime, item_type: 'wild' },
      { name: 'Skip', item_type: 'other' },
   ];

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const rejected = WarningFixedTimeDraftFilter.rejectedOccurrenceKeys(
      items,
      (item) => item.item_type === 'wild'
   );
   const keep = WarningFixedTimeDraftFilter.keepDraftItem(
      { name: 'Other Talk' },
      rejected
   );

   assert.equal(keep, true);
});
