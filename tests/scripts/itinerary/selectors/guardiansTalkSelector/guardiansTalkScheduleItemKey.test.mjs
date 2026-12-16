import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { GuardiansTalkScheduleItemKey } from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import { WildEncounterScheduleItemKey } from '../../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { ScheduleItemKeySeparator } from '../../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;
const TIME_11_30 = ZooClockTimeHelper.timeKeyString(11, 30);
const TIME_12_00 = ZooClockTimeHelper.timeKeyString(12, 0);

test('Test_FromWire_TestNameStartAndEnd_ExpectKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const wire = [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new GuardiansTalkScheduleItemKey(name, startTime, endTime));
});


test('Test_FromWire_TestNameAndStart_ExpectKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const wire = [name, startTime].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new GuardiansTalkScheduleItemKey(name, startTime));
});


test('Test_FromWire_TestNameOnly_ExpectNull', () => {
   const wire = AMUR_TIGER;

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestEmptyStart_ExpectNull', () => {
   const name = AMUR_TIGER;
   const wire = `${name}${ScheduleItemKeySeparator.VALUE}`;

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestEnclosure_ExpectKey', () => {
   const name = MASAI_GIRAFFE;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const enclosureName = 'Giraffe House';
   const wire = [name, startTime, endTime, enclosureName].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.deepEqual(
      key,
      new GuardiansTalkScheduleItemKey(name, startTime, endTime, enclosureName)
   );
});


test('Test_FromWire_TestBlankEnclosure_ExpectTimedKey', () => {
   const name = MASAI_GIRAFFE;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const wire = [name, startTime, endTime, '   '].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new GuardiansTalkScheduleItemKey(name, startTime, endTime));
});


test('Test_FromWire_TestBlankEndWithEnclosure_ExpectNull', () => {
   const name = MASAI_GIRAFFE;
   const startTime = TIME_11_30;
   const enclosureName = 'Outdoor';
   const wire = [name, startTime, '   ', enclosureName].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestEmptyEnd_ExpectNull', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const wire = [name, startTime, ''].join(ScheduleItemKeySeparator.VALUE);

   const key = GuardiansTalkScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromRow_TestNameFields_ExpectKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const row = {
      name,
      start_time: startTime,
      end_time: endTime,
   };

   const key = GuardiansTalkScheduleItemKey.fromRow(row);

   assert.deepEqual(key, new GuardiansTalkScheduleItemKey(name, startTime, endTime));
});


test('Test_FromRow_TestTalkNameAlias_ExpectKey', () => {
   const talkName = 'Lion Talk';
   const startTime = ZooClockTimeHelper.displayString(13, 0);
   const row = {
      talk_name: talkName,
      start_time: startTime,
   };

   const key = GuardiansTalkScheduleItemKey.fromRow(row);

   assert.deepEqual(key, new GuardiansTalkScheduleItemKey(talkName, startTime));
});


test('Test_FromRow_TestEnclosure_ExpectKey', () => {
   const name = MASAI_GIRAFFE;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const enclosureName = 'Outdoor';
   const row = {
      name,
      start_time: startTime,
      end_time: endTime,
      enclosure_name: enclosureName,
   };

   const key = GuardiansTalkScheduleItemKey.fromRow(row);

   assert.deepEqual(
      key,
      new GuardiansTalkScheduleItemKey(name, startTime, endTime, enclosureName)
   );
});


test('Test_FromRow_TestMissingStart_ExpectNull', () => {
   const name = AMUR_TIGER;
   const row = { name };

   const key = GuardiansTalkScheduleItemKey.fromRow(row);

   assert.equal(key, null);
});


test('Test_ToWire_TestEnclosure_ExpectJoined', () => {
   const name = MASAI_GIRAFFE;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const enclosureName = 'Outdoor';
   const key = new GuardiansTalkScheduleItemKey(name, startTime, endTime, enclosureName);

   const wire = key.toWire();

   assert.equal(
      wire,
      [name, startTime, endTime, enclosureName].join(ScheduleItemKeySeparator.VALUE)
   );
});


test('Test_ToWire_TestWithEnd_ExpectJoined', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new GuardiansTalkScheduleItemKey(name, startTime, endTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_ToWire_TestWithoutEnd_ExpectJoined', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const key = new GuardiansTalkScheduleItemKey(name, startTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_GuardiansTalkScheduleItemKey_TestToWire_ExpectJoined', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new GuardiansTalkScheduleItemKey(name, startTime, endTime);

   const wire = key.toWire();

   assert.equal(wire, [name, startTime, endTime].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_GuardiansTalkScheduleItemKey_TestFromWire_ExpectSameKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new GuardiansTalkScheduleItemKey(name, startTime, endTime);

   const parsed = GuardiansTalkScheduleItemKey.fromWire(key.toWire());

   assert.deepEqual(parsed, key);
});


test('Test_GuardiansTalkScheduleItemKey_TestFromRow_ExpectSameKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_11_30;
   const endTime = TIME_12_00;
   const key = new GuardiansTalkScheduleItemKey(name, startTime, endTime);

   const parsed = GuardiansTalkScheduleItemKey.fromRow({
      name,
      start_time: startTime,
      end_time: endTime,
   });

   assert.deepEqual(parsed, key);
});
