import assert from 'node:assert/strict';
import test from 'node:test';

import { JoinedTimesFormatter } from '../../../scripts/shared/joinedTimesFormatter.js';
import { Strings } from '../../../scripts/strings.js';

const TIME_11_00_AM = '11:00 AM';
const TIME_2_00_PM = '2:00 PM';

test('Test_Format_TestTrimmedTimes_ExpectJoined', () => {
   const morning = TIME_11_00_AM;
   const afternoon = TIME_2_00_PM;
   const times = [morning, afternoon];

   const formatted = JoinedTimesFormatter.format(times);

   assert.equal(formatted, `${morning}${Strings.format.listJoin}${afternoon}`);
});


test('Test_Format_TestWhitespaceAndBlank_ExpectTrimmedJoined', () => {
   const morning = TIME_11_00_AM;
   const afternoon = TIME_2_00_PM;
   const times = [` ${morning} `, '', afternoon];

   const formatted = JoinedTimesFormatter.format(times);

   assert.equal(formatted, `${morning}${Strings.format.listJoin}${afternoon}`);
});


test('Test_Format_TestNull_ExpectEmptyString', () => {
   const times = null;

   const formatted = JoinedTimesFormatter.format(times);

   assert.equal(formatted, '');
});


test('Test_Format_TestUndefined_ExpectEmptyString', () => {
   const times = undefined;

   const formatted = JoinedTimesFormatter.format(times);

   assert.equal(formatted, '');
});
