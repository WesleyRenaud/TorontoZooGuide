import assert from 'node:assert/strict';
import test from 'node:test';

import { ScheduledOccurrenceTimeModel } from '../../../scripts/itinerary/scheduledOccurrenceTimeModel.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const TIME_13_00 = ZooClockTimeHelper.timeKeyString(13, 0);

test('Test_BuildScheduledOccurrenceTimeRange_TestStartOnly_ExpectDisplay', () => {
   const startTime = TIME_13_00;
   const occurrence = { start_time: startTime };

   const display = ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange(occurrence);

   assert.equal(display, ZooClockTimeHelper.displayString(13, 0));
});


test('Test_BuildScheduledOccurrenceTimeRange_TestRange_ExpectDisplay', () => {
   const startTime = TIME_13_00;
   const endTime = ZooClockTimeHelper.timeKeyString(13, 30);
   const occurrence = { start_time: startTime, end_time: endTime };

   const display = ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange(occurrence);

   assert.equal(display, `${ZooClockTimeHelper.displayString(13, 0)} - ${ZooClockTimeHelper.displayString(13, 30)}`);
});


test('Test_BuildScheduledOccurrenceTimeRange_TestMissing_ExpectEmpty', () => {
   const occurrence = {};

   const display = ScheduledOccurrenceTimeModel.buildScheduledOccurrenceTimeRange(occurrence);

   assert.equal(display, '');
});
