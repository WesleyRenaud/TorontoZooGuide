import assert from 'node:assert/strict';
import { test } from 'node:test';

import { makeScheduledItem } from '../../../helpers/scheduledPillTestSetup.mjs';
import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ScheduledPillChecker } from '../../../../../scripts/itinerary/panel/components/scheduledPillChecker.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { TimelineLayoutConstants } from '../../../../../scripts/shared/timelineLayoutConstants.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { Strings } from '../../../../../scripts/strings.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const LAKE_MALAWI_CICHLID = 'Lake Malawi Cichlid';
const MARABOU_STORK_SAVANNA_OVERLOOK = 'Marabou Stork • Savanna Overlook';
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;
const TIME_10_00 = ZooClockTimeHelper.timeKeyString(10, 0);
const TIME_9_30 = '9:30';

test('Test_GetScheduledItemEndMinutes_TestParsedEnd_ExpectEndMinutes', () => {
   const startMinutes = ZooClockTimeHelper.parseMinutes(TIME_10_00);
   const endMinutes = ZooClockTimeHelper.parseMinutes(ZooClockTimeHelper.timeKeyString(10, 15));
   const scheduledItem = {
      startMinutes,
      maximumDuration: 8,
      endMinutes,
   };

   const result = ScheduledPillChecker.getScheduledItemEndMinutes(scheduledItem);

   assert.equal(result, endMinutes);
});


test('Test_GetScheduledItemEndMinutes_TestMissingEnd_ExpectNaN', () => {
   const scheduledItem = {
      startMinutes: ZooClockTimeHelper.parseMinutes(TIME_10_00),
      maximumDuration: 8,
   };

   const result = ScheduledPillChecker.getScheduledItemEndMinutes(scheduledItem);

   assert.ok(Number.isNaN(result));
});


test('Test_GetScheduledItemTimeRange_TestStartAndEnd_ExpectRange', () => {
   const startMinutes = ZooClockTimeHelper.parseMinutes(TIME_9_30);
   const endMinutes = ZooClockTimeHelper.parseMinutes(TIME_10_00);
   const scheduledItem = { startMinutes, endMinutes };

   const range = ScheduledPillChecker.getScheduledItemTimeRange(scheduledItem);

   assert.deepEqual(range, {
      startMinutes: scheduledItem.startMinutes,
      endMinutes: scheduledItem.endMinutes,
   });
});


test('Test_GetScheduledPillVisualBand_TestShortVisit_ExpectMinDisplaySpan', () => {
   const startMinutes = ZooClockTimeHelper.parseMinutes(TIME_9_30);
   const durationMinutes = 2;
   const scheduledItem = makeScheduledItem('Capybara', startMinutes, durationMinutes, startMinutes);

   const band = ScheduledPillChecker.getScheduledPillVisualBand(scheduledItem);

   assert.equal(
      band.endMinutes - band.startMinutes,
      ScheduledPillChecker.getScheduledPillMinDisplayMinutes()
   );
});


test('Test_GetScheduledPillVisualBand_TestClusteredSummary_ExpectSpan', () => {
   const firstStart = ZooClockTimeHelper.parseMinutes(TIME_9_30);
   const secondStart = ZooClockTimeHelper.parseMinutes('9:35');
   const durationMinutes = 2;

   const band = ScheduledPillChecker.getScheduledPillVisualBand({
      summaryItems: [
         makeScheduledItem('Capybara', firstStart, durationMinutes, firstStart),
         makeScheduledItem(TestPlaces.animals.CHEETAH, secondStart, durationMinutes, firstStart),
      ],
   });

   assert.ok(band.startMinutes < firstStart);
   assert.ok(band.endMinutes > firstStart + durationMinutes);
});


test('Test_FormatScheduledPillGroupLabel_TestSingleViewingSpot_ExpectLabel', () => {
   const label = MARABOU_STORK_SAVANNA_OVERLOOK;
   const items = [{ label }];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(groupLabel, label);
});


test('Test_FormatScheduledPillGroupLabel_TestTwoViewingSpots_ExpectCounted', () => {
   const firstLabel = MARABOU_STORK_SAVANNA_OVERLOOK;
   const items = [
      { label: firstLabel },
      { label: 'Southern Ground Hornbill • Savanna Overlook' },
   ];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(
      groupLabel,
      Strings.itinerary.dayPlanner.scheduledPillGroupLabel(firstLabel, items.length - 1)
   );
});


test('Test_FormatScheduledPillGroupLabel_TestSingleAnimal_ExpectLabel', () => {
   const label = AFRICAN_LION;
   const items = [{ label }];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(groupLabel, label);
});


test('Test_FormatScheduledPillGroupLabel_TestTwoAnimals_ExpectCounted', () => {
   const firstLabel = AFRICAN_LION;
   const items = [
      { label: firstLabel },
      { label: TestPlaces.animals.CHEETAH },
   ];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(
      groupLabel,
      Strings.itinerary.dayPlanner.scheduledPillGroupLabel(firstLabel, items.length - 1)
   );
});


test('Test_FormatScheduledPillGroupLabel_TestLongestVisit_ExpectPreferred', () => {
   const giraffe = MASAI_GIRAFFE;
   const items = [
      { label: LAKE_MALAWI_CICHLID, maximumDuration: 2 },
      { label: giraffe, maximumDuration: TimelineLayoutConstants.TIMELINE_SLOT_MINUTES },
   ];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(
      groupLabel,
      Strings.itinerary.dayPlanner.scheduledPillGroupLabel(giraffe, items.length - 1)
   );
});


test('Test_GetScheduledItemMaximumDuration_TestEndMinusStart_ExpectDuration', () => {
   const startMinutes = ZooClockTimeHelper.parseMinutes(TIME_10_00);
   const durationMinutes = TimelineLayoutConstants.TIMELINE_SLOT_MINUTES;
   const scheduledItem = {
      startMinutes,
      endMinutes: startMinutes + durationMinutes,
   };

   const duration = ScheduledPillChecker.getScheduledItemMaximumDuration(scheduledItem);

   assert.equal(duration, durationMinutes);
});


test('Test_FormatScheduledPillGroupLabel_TestEmpty_ExpectBlank', () => {
   const items = [];

   const groupLabel = ScheduledPillChecker.formatScheduledPillGroupLabel(items);

   assert.equal(groupLabel, '');
});


test('Test_SortScheduledItemsForGroupDisplay_TestMaxDuration_ExpectOrdered', () => {
   const giraffe = { label: MASAI_GIRAFFE, maximumDuration: TimelineLayoutConstants.TIMELINE_SLOT_MINUTES };
   const panda = { label: TestPlaces.animals.RED_PANDA, maximumDuration: 8 };
   const cichlid = { label: LAKE_MALAWI_CICHLID, maximumDuration: 2 };
   const items = [cichlid, giraffe, panda];

   const sorted = ScheduledPillChecker.sortScheduledItemsForGroupDisplay(items);

   assert.deepEqual(
      sorted.map((item) => item.label),
      [giraffe.label, panda.label, cichlid.label]
   );
});
