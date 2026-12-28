import assert from 'node:assert/strict';
import test from 'node:test';

import { OpeningScheduleChecker } from '../../../../scripts/consoleOperations/forms/openingScheduleChecker.js';
import { OpeningScheduleOverlapErrorType } from '../../../../scripts/shared/enums/openingScheduleOverlapErrorType.js';


test('Test_ResultHasOpeningScheduleOverlap_TestCamelErrorType_ExpectTrue', () => {
   const result = { errorType: OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE };

   const hasOverlap = OpeningScheduleChecker.resultHasOpeningScheduleOverlap(result);

   assert.equal(hasOverlap, true);
});


test('Test_ResultHasOpeningScheduleOverlap_TestSnakeErrorType_ExpectTrue', () => {
   const result = { error_type: OpeningScheduleOverlapErrorType.OVERLAPPING_SCHEDULE };

   const hasOverlap = OpeningScheduleChecker.resultHasOpeningScheduleOverlap(result);

   assert.equal(hasOverlap, true);
});


test('Test_ResultHasOpeningScheduleOverlap_TestNull_ExpectFalse', () => {
   const result = null;

   const hasOverlap = OpeningScheduleChecker.resultHasOpeningScheduleOverlap(result);

   assert.equal(hasOverlap, false);
});


test('Test_ResultHasOpeningScheduleOverlap_TestEmptyObject_ExpectFalse', () => {
   const result = {};

   const hasOverlap = OpeningScheduleChecker.resultHasOpeningScheduleOverlap(result);

   assert.equal(hasOverlap, false);
});


test('Test_ResultHasOpeningScheduleOverlap_TestOtherErrorType_ExpectFalse', () => {
   const result = { errorType: 'other' };

   const hasOverlap = OpeningScheduleChecker.resultHasOpeningScheduleOverlap(result);

   assert.equal(hasOverlap, false);
});
