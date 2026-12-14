import assert from 'node:assert/strict';
import test from 'node:test';

import { JoinedTimesFormatter } from '../../../scripts/shared/joinedTimesFormatter.js';
import { MapOccurrenceTimesFormatter } from '../../../scripts/tooltips/mapOccurrenceTimesFormatter.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';

const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);

test('Test_Format_TestJoinedTimes_ExpectCommaSeparated', () => {
   const morning = TIME_11_00_AM;
   const afternoon = ZooClockTimeHelper.displayString(14, 0);
   const item = {
      times: [morning, afternoon],
      start_time: morning,
   };

   const formatted = MapOccurrenceTimesFormatter.format(item);

   assert.equal(formatted, JoinedTimesFormatter.format(item.times));
});


test('Test_Format_TestMissingTimes_ExpectStartTimeFallback', () => {
   const startTime = TIME_11_00_AM;
   const item = { start_time: startTime };

   const formatted = MapOccurrenceTimesFormatter.format(item);

   assert.equal(formatted, startTime);
});


test('Test_Format_TestEmptyItem_ExpectEmptyString', () => {
   const item = {};

   const formatted = MapOccurrenceTimesFormatter.format(item);

   assert.equal(formatted, '');
});
