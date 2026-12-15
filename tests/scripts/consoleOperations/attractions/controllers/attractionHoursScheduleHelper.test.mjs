import assert from 'node:assert/strict';
import test from 'node:test';

import { AttractionHoursScheduleHelper } from '../../../../../scripts/consoleOperations/attractions/controllers/attractionHoursScheduleHelper.js';
import { DayPlannerScheduleController } from '../../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_09_00 = ZooClockTimeHelper.timeKeyString(9, 0);
const TIME_17_00 = ZooClockTimeHelper.timeKeyString(17, 0);

test('Test_TimePairIsOrdered_TestOrderedTimes_ExpectTrue', () => {
   const startTime = TIME_09_00;
   const endTime = TIME_17_00;

   const isOrdered = AttractionHoursScheduleHelper.timePairIsOrdered(startTime, endTime);

   assert.equal(
      isOrdered,
      DayPlannerScheduleController.parseClockTimeMinutes(startTime)
         < DayPlannerScheduleController.parseClockTimeMinutes(endTime)
   );
});


test('Test_TimePairIsOrdered_TestReversedTimes_ExpectFalse', () => {
   const startTime = TIME_17_00;
   const endTime = TIME_09_00;

   const isOrdered = AttractionHoursScheduleHelper.timePairIsOrdered(startTime, endTime);

   assert.equal(isOrdered, false);
});


test('Test_TimePairIsOrdered_TestInvalidStart_ExpectFalse', () => {
   const startTime = 'bad';
   const endTime = TIME_17_00;

   const isOrdered = AttractionHoursScheduleHelper.timePairIsOrdered(startTime, endTime);

   assert.equal(isOrdered, false);
});
