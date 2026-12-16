import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ScheduledOccurrenceSorter } from '../../../scripts/itinerary/scheduledOccurrenceSorter.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';


test('Test_SortScheduledOccurrencesByStartTime_TestRows_ExpectOrdered', () => {
   const first = { name: 'African Lion Talk', start_time: ZooClockTimeHelper.timeKeyString(9, 0) };
   const second = { name: TestPlaces.transportation.ZOOMMOBILE, start_time: ZooClockTimeHelper.timeKeyString(13, 0) };
   const untimed = { name: TestPlaces.attractions.CONSERVATION_CAROUSEL, start_time: '' };
   const rows = [second, first, untimed];

   const sorted = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime(rows);

   assert.deepEqual(
      sorted.map((row) => row.name),
      [first.name, second.name, untimed.name]
   );
});


test('Test_SortScheduledOccurrencesByStartTime_TestNull_ExpectEmpty', () => {
   const rows = null;

   const sorted = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime(rows);

   assert.deepEqual(sorted, []);
});


test('Test_SortScheduledOccurrencesByStartTime_TestSelectorRows_ExpectSortedByStart', () => {
   const kangaroo = { name: 'Kangaroo', start_time: ZooClockTimeHelper.displayString(15, 30) };
   const rhinos = { name: 'Guardians of White Rhinos', start_time: ZooClockTimeHelper.displayString(14, 0) };
   const capybara = { name: 'Capybara', start_time: ZooClockTimeHelper.displayString(13, 30) };
   const armadillos = { name: 'Ballin\' with the Armadillos', start_time: ZooClockTimeHelper.displayString(11, 0) };
   const howls = { name: TestPlaces.encounters.FROM_HOWLS_TO_HONKS, start_time: ZooClockTimeHelper.displayString(13, 0) };
   const rows = [kangaroo, rhinos, capybara, armadillos, howls];

   const sorted = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime(rows);

   assert.equal(sorted.at(Position.FIRST).name, armadillos.name);
   assert.equal(sorted.at(Position.SECOND).name, howls.name);
   assert.equal(sorted.at(Position.THIRD).name, capybara.name);
   assert.equal(sorted.at(Position.FOURTH).name, rhinos.name);
   assert.equal(sorted.at(Position.LAST).name, kangaroo.name);
});


test('Test_SortScheduledOccurrencesByStartTime_TestCustomTimeField_ExpectSortedAndUnparsedLast', () => {
   const missing = { name: 'Missing Time' };
   const morning = { name: 'Morning', time: ZooClockTimeHelper.timeKeyString(10, 0) };
   const badTime = { name: 'Bad Time', time: 'soon' };
   const afternoon = { name: 'Afternoon', time: ZooClockTimeHelper.timeKeyString(14, 0) };
   const rows = [missing, morning, badTime, afternoon];

   const sorted = ScheduledOccurrenceSorter.sortScheduledOccurrencesByStartTime(
      rows,
      (row) => row.time
   );

   assert.equal(sorted.at(Position.FIRST).name, morning.name);
   assert.equal(sorted.at(Position.SECOND).name, afternoon.name);
   assert.equal(sorted.at(Position.THIRD).name, missing.name);
   assert.equal(sorted.at(Position.LAST).name, badTime.name);
});
