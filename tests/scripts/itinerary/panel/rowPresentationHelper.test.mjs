import assert from 'node:assert/strict';
import test from 'node:test';

import { RowPresentationHelper } from '../../../../scripts/itinerary/panel/rowPresentationHelper.js';
import { Strings } from '../../../../scripts/strings.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';


test('Test_BuildTimeFieldLine_TestBlank_ExpectEmpty', () => {
   const value = '';

   const line = RowPresentationHelper.buildTimeFieldLine(value);

   assert.equal(line, value);
});


test('Test_BuildTimeFieldLine_TestClockTime_ExpectLabeled', () => {
   const clockTime = ZooClockTimeHelper.displayString(13, 0);

   const line = RowPresentationHelper.buildTimeFieldLine(clockTime);

   assert.equal(line, Strings.format.labeledValue(Strings.labels.time, clockTime));
});
