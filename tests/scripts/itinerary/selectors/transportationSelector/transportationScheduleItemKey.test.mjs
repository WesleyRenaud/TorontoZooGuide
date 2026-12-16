import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { TransportationScheduleItemKey } from '../../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';
import { ScheduleItemKeySeparator } from '../../../../../scripts/itinerary/scheduleItemKeySeparator.js';


test('Test_FromRow_TestValidFlag_ExpectKey', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const addedAsAttraction = true;
   const row = { name, added_as_attraction: addedAsAttraction };

   const key = TransportationScheduleItemKey.fromRow(row);

   assert.deepEqual(key, new TransportationScheduleItemKey(name, addedAsAttraction));
});


test('Test_FromRow_TestMissingFlag_ExpectNull', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const row = { name };

   const key = TransportationScheduleItemKey.fromRow(row);

   assert.equal(key, null);
});


test('Test_FromRow_TestBlankName_ExpectNull', () => {
   const row = { name: '', added_as_attraction: false };

   const key = TransportationScheduleItemKey.fromRow(row);

   assert.equal(key, null);
});


test('Test_FromWire_TestZero_ExpectNotAttraction', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const attractionFlag = '0';
   const wire = [name, attractionFlag].join(ScheduleItemKeySeparator.VALUE);

   const key = TransportationScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new TransportationScheduleItemKey(name, Boolean(Number(attractionFlag))));
});


test('Test_FromWire_TestOne_ExpectAttraction', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const attractionFlag = '1';
   const wire = [name, attractionFlag].join(ScheduleItemKeySeparator.VALUE);

   const key = TransportationScheduleItemKey.fromWire(wire);

   assert.deepEqual(key, new TransportationScheduleItemKey(name, Boolean(Number(attractionFlag))));
});


test('Test_FromWire_TestNameOnly_ExpectNull', () => {
   const wire = TestPlaces.transportation.ZOOMMOBILE;

   const key = TransportationScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestMissingName_ExpectNull', () => {
   const attractionFlag = '0';
   const wire = `${ScheduleItemKeySeparator.VALUE}${attractionFlag}`;

   const key = TransportationScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_FromWire_TestInvalidFlag_ExpectNull', () => {
   const name = 'Zoomobile';
   const attractionFlag = 'yes';
   const wire = [name, attractionFlag].join(ScheduleItemKeySeparator.VALUE);

   const key = TransportationScheduleItemKey.fromWire(wire);

   assert.equal(key, null);
});


test('Test_ToWire_TestNotAttraction_ExpectJoined', () => {
   const name = 'Zoomobile';
   const addedAsAttraction = false;
   const key = new TransportationScheduleItemKey(name, addedAsAttraction);

   const wire = key.toWire();

   assert.equal(wire, TransportationScheduleItemKey.fromWire(
      [name, '0'].join(ScheduleItemKeySeparator.VALUE)
   ).toWire());
});


test('Test_ToWire_TestAttraction_ExpectJoined', () => {
   const name = 'Zoomobile';
   const addedAsAttraction = true;
   const key = new TransportationScheduleItemKey(name, addedAsAttraction);

   const wire = key.toWire();

   assert.equal(wire, TransportationScheduleItemKey.fromWire(
      [name, '1'].join(ScheduleItemKeySeparator.VALUE)
   ).toWire());
});


test('Test_TransportationScheduleItemKey_TestWireRoundTrip_ExpectSameKey', () => {
   const name = 'Zoomobile';
   const addedAsAttraction = false;
   const key = new TransportationScheduleItemKey(name, addedAsAttraction);

   const parsed = TransportationScheduleItemKey.fromWire(key.toWire());

   assert.deepEqual(parsed, key);
   assert.equal(key.toWire(), parsed.toWire());
});


test('Test_TransportationScheduleItemKey_TestFromRow_ExpectSameKey', () => {
   const name = 'Zoomobile';
   const addedAsAttraction = false;
   const key = new TransportationScheduleItemKey(name, addedAsAttraction);

   const parsed = TransportationScheduleItemKey.fromRow({
      name,
      added_as_attraction: addedAsAttraction,
   });

   assert.deepEqual(parsed, key);
});


test('Test_TransportationScheduleItemKey_TestFromWireNameOnly_ExpectNull', () => {
   const name = 'Zoomobile';

   const parsed = TransportationScheduleItemKey.fromWire(name);

   assert.equal(parsed, null);
});


test('Test_TransportationScheduleItemKey_TestFromRowWithoutFlag_ExpectNull', () => {
   const item = { name: 'Zoomobile' };

   const parsed = TransportationScheduleItemKey.fromRow(item);

   assert.equal(parsed, null);
});
