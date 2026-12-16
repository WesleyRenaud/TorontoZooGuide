import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { GuardiansTalkScheduleItemKey } from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import { WildEncounterScheduleItemKey } from '../../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { ScheduleItemKeySeparator } from '../../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const TIME_11_30 = ZooClockTimeHelper.timeKeyString(11, 30);
const TIME_12_00 = ZooClockTimeHelper.timeKeyString(12, 0);
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);
const TIME_1_30_PM = ZooClockTimeHelper.displayString(13, 30);

test('Test_FromWire_TestNameStartAndEnd_ExpectKey', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const endTime = TIME_1_30_PM;
   const wire = [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE);

   const key = WildEncounterScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new WildEncounterScheduleItemKey(name, startTime, endTime));
});


test('Test_FromWire_TestNameAndStart_ExpectKey', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const wire = [name, startTime].join(ScheduleItemKeySeparator.VALUE);

   const key = WildEncounterScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new WildEncounterScheduleItemKey(name, startTime));
});


test('Test_FromWire_TestNameOnly_ExpectNull', () => {
   const wire = 'Giraffe';

   const key = WildEncounterScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestEmptyStart_ExpectNull', () => {
   const name = 'Giraffe';
   const wire = `${name}${ScheduleItemKeySeparator.VALUE}`;

   const key = WildEncounterScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestEmptyEnd_ExpectNull', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const wire = [name, startTime, ''].join(ScheduleItemKeySeparator.VALUE);

   const key = WildEncounterScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromRow_TestNameFields_ExpectKey', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const endTime = TIME_1_30_PM;
   const row = {
      name,
      start_time: startTime,
      end_time: endTime,
   };

   const key = WildEncounterScheduleItemKey.fromRow(row);

   assert.deepEqual(key, new WildEncounterScheduleItemKey(name, startTime, endTime));
});


test('Test_FromRow_TestWildEncounterAlias_ExpectKey', () => {
   const encounterName = 'Otter Feed';
   const startTime = ZooClockTimeHelper.displayString(14, 0);
   const row = {
      wild_encounter: encounterName,
      start_time: startTime,
   };

   const key = WildEncounterScheduleItemKey.fromRow(row);

   assert.deepEqual(key, new WildEncounterScheduleItemKey(encounterName, startTime));
});


test('Test_FromRow_TestMissingStart_ExpectNull', () => {
   const name = 'Giraffe';
   const row = { name };

   const key = WildEncounterScheduleItemKey.fromRow(row);

   assert.equal(key, null);
});


test('Test_ToWire_TestWithEnd_ExpectJoined', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const endTime = TIME_1_30_PM;
   const key = new WildEncounterScheduleItemKey(name, startTime, endTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_ToWire_TestWithoutEnd_ExpectJoined', () => {
   const name = 'Giraffe';
   const startTime = TIME_1_00_PM;
   const key = new WildEncounterScheduleItemKey(name, startTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_WildEncounterScheduleItemKey_TestToWire_ExpectJoined', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new WildEncounterScheduleItemKey(name, startTime, endTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_WildEncounterScheduleItemKey_TestFromWire_ExpectSameKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new WildEncounterScheduleItemKey(name, startTime, endTime);

   const parsed = WildEncounterScheduleItemKey.fromWire(key.toWire());

   assert.deepEqual(parsed, key);
});


test('Test_WildEncounterScheduleItemKey_TestFromRow_ExpectSameKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new WildEncounterScheduleItemKey(name, startTime, endTime);

   const parsed = WildEncounterScheduleItemKey.fromRow({
      name,
      start_time: startTime,
      end_time: endTime,
   });

   assert.deepEqual(parsed, key);
});
