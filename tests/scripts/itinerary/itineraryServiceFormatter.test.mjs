import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryClient } from '../../../scripts/api/itineraryClient.js';
import { ItineraryServiceFormatter } from '../../../scripts/itinerary/itineraryServiceFormatter.js';
import { ItineraryServiceTimeRunner } from '../../../scripts/itinerary/itineraryServiceTimeRunner.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../scripts/shared/zooClockTimeHelper.js';


test('Test_SetItineraryArrivalTime_TestValue_ExpectTimeRunner', async () => {
   const calls = [];
   const original = ItineraryServiceTimeRunner.setItineraryTimeAndDispatch;
   const time = ZooClockTimeHelper.displayString(10, 0);
   const dispatched = { ok: true };
   ItineraryServiceTimeRunner.setItineraryTimeAndDispatch = async (requestFn, nextTime) => {
      calls.push({ requestFn, time: nextTime });
      return dispatched;
   };

   using cleanup = deferCleanup(() => {
      ItineraryServiceTimeRunner.setItineraryTimeAndDispatch = original;
   });

   const result = await ItineraryServiceFormatter.setItineraryArrivalTime(time);

   assert.deepEqual(result, dispatched);
   assert.equal(calls.length, 1);
   assert.equal(calls[Position.FIRST].requestFn, ItineraryClient.setItineraryArrivalTimeRequest);
   assert.equal(calls[Position.FIRST].time, time);
});


test('Test_SetItineraryDepartureTime_TestValue_ExpectTimeRunner', async () => {
   const calls = [];
   const original = ItineraryServiceTimeRunner.setItineraryTimeAndDispatch;
   const time = ZooClockTimeHelper.displayString(16, 0);
   const dispatched = { ok: true };
   ItineraryServiceTimeRunner.setItineraryTimeAndDispatch = async (requestFn, nextTime) => {
      calls.push({ requestFn, time: nextTime });
      return dispatched;
   };

   using cleanup = deferCleanup(() => {
      ItineraryServiceTimeRunner.setItineraryTimeAndDispatch = original;
   });

   const result = await ItineraryServiceFormatter.setItineraryDepartureTime(time);

   assert.deepEqual(result, dispatched);
   assert.equal(calls.length, 1);
   assert.equal(calls[Position.FIRST].requestFn, ItineraryClient.setItineraryDepartureTimeRequest);
   assert.equal(calls[Position.FIRST].time, time);
});
