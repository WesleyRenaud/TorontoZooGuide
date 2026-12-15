import assert from 'node:assert/strict';
import test from 'node:test';

import { DayPlannerScheduleController } from '../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { DayPlannerScheduleHelper } from '../../../../scripts/itinerary/panel/dayPlannerScheduleHelper.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { TimelineLayoutConstants } from '../../../../scripts/shared/timelineLayoutConstants.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_08_45 = ZooClockTimeHelper.timeKeyString(8, 45);
const TIME_09_00 = ZooClockTimeHelper.timeKeyString(9, 0);
const TIME_09_30 = ZooClockTimeHelper.timeKeyString(9, 30);
const TIME_10_00 = ZooClockTimeHelper.timeKeyString(10, 0);
const TIME_10_30 = ZooClockTimeHelper.timeKeyString(10, 30);
const TIME_11_00 = ZooClockTimeHelper.timeKeyString(11, 0);
const TIME_15_30 = ZooClockTimeHelper.timeKeyString(15, 30);
const TIME_16_00 = ZooClockTimeHelper.timeKeyString(16, 0);
const TIME_19_00 = ZooClockTimeHelper.timeKeyString(19, 0);
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);

installDomTestHooks();


test('Test_ParseClockTimeMinutes_TestHoursMinutes_ExpectMinutes', () => {
   const hour = 9;
   const minute = 30;
   const clockTime = ZooClockTimeHelper.timeKeyString(hour, minute);

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, hour * 60 + minute);
});


test('Test_ParseClockTimeMinutes_TestHoursMinutesSeconds_ExpectFractionalMinutes', () => {
   const hour = 9;
   const minute = 30;
   const second = 30;
   const clockTime = ZooClockTimeHelper.timeKeyString(hour, minute, second);

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, hour * 60 + minute + second / 60);
});


test('Test_ParseClockTimeMinutes_TestAfternoon_ExpectMinutes', () => {
   const clockTime = TIME_1_00_PM;

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, 13 * 60);
});


test('Test_ParseClockTimeMinutes_TestMidnightMinutes_ExpectMinutes', () => {
   const clockTime = ZooClockTimeHelper.displayString(0, 15);

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, 15);
});


test('Test_ParseClockTimeMinutes_TestInvalidHour_ExpectNull', () => {
   const clockTime = '25:00';

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_ParseClockTimeMinutes_TestNonClock_ExpectNull', () => {
   const clockTime = 'bad';

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_ParseClockTimeMinutes_TestEmpty_ExpectNull', () => {
   const clockTime = '';

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_ParseClockTimeMinutes_TestInvalidMinute_ExpectNull', () => {
   const clockTime = ZooClockTimeHelper.displayString(13, 99);

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_ParseClockTimeMinutes_TestZeroHourAm_ExpectNull', () => {
   const clockTime = '0:00 AM';

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_ParseClockTimeMinutes_TestInvalidSecond_ExpectNull', () => {
   const clockTime = ZooClockTimeHelper.displayString(13, 0, 99);

   const minutes = DayPlannerScheduleController.parseClockTimeMinutes(clockTime);

   assert.equal(minutes, null);
});


test('Test_FormatMinutesAsScheduleTimeKey_TestMinutes_ExpectKey', () => {
   const hour = 9;
   const minute = 5;
   const minutes = hour * 60 + minute;

   const key = DayPlannerScheduleController.formatMinutesAsScheduleTimeKey(minutes);

   assert.equal(key, ZooClockTimeHelper.timeKeyString(hour, minute));
});


test('Test_FormatMinutesAsClockTime_TestAfternoon_ExpectClock', () => {
   const minutes = 13 * 60;

   const clockTime = DayPlannerScheduleController.formatMinutesAsClockTime(minutes);

   assert.match(clockTime, /1:00\s*PM/i);
});


test('Test_CollectFixedZooScheduleStartMinutes_TestItems_ExpectMinutes', () => {
   const talkTime = TIME_1_00_PM;
   const encounterTime = TIME_10_30;
   const itinerary = {
      guardiansTalks: [
         { start_time: TIME_11_00, is_deleted: true },
         { start_time: talkTime },
      ],
      wildEncounters: [
         { start_time: encounterTime },
         { start_time: 'bad' },
      ],
   };

   const minutes = DayPlannerScheduleController.collectFixedZooScheduleStartMinutes(itinerary);

   assert.deepEqual(
      minutes.sort((left, right) => left - right),
      [
         DayPlannerScheduleController.parseClockTimeMinutes(encounterTime),
         DayPlannerScheduleController.parseClockTimeMinutes(talkTime),
      ]
   );
});


test('Test_EarliestFixedZooScheduleStartMinutes_TestItems_ExpectEarliest', () => {
   const encounterTime = TIME_10_30;
   const itinerary = {
      guardiansTalks: [
         { start_time: TIME_11_00, is_deleted: true },
         { start_time: TIME_1_00_PM },
      ],
      wildEncounters: [
         { start_time: encounterTime },
         { start_time: 'bad' },
      ],
   };

   const minutes = DayPlannerScheduleController.earliestFixedZooScheduleStartMinutes(itinerary);

   assert.equal(minutes, DayPlannerScheduleController.parseClockTimeMinutes(encounterTime));
});


test('Test_EarliestFixedZooScheduleStartMinutes_TestEmpty_ExpectNull', () => {
   const itinerary = {};

   const minutes = DayPlannerScheduleController.earliestFixedZooScheduleStartMinutes(itinerary);

   assert.equal(minutes, null);
});


test('Test_ResolveDayPlannerTimelineStartMinutes_TestEarlyAdmission_ExpectEarly', () => {
   const earlyAdmissionTime = TIME_09_00;
   const hours = { earlyAdmissionTime, openTime: TIME_09_30 };
   const itinerary = { arrivalTime: TIME_10_00 };

   const minutes = DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes(hours, itinerary);

   assert.equal(minutes, DayPlannerScheduleController.parseClockTimeMinutes(earlyAdmissionTime));
});


test('Test_ResolveDayPlannerTimelineStartMinutes_TestEarlierTalk_ExpectTalk', () => {
   const talkTime = TIME_08_45;
   const hours = { openTime: TIME_09_30 };
   const itinerary = {
      arrivalTime: TIME_10_00,
      guardiansTalks: [{ start_time: talkTime }],
   };

   const minutes = DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes(hours, itinerary);

   assert.equal(minutes, DayPlannerScheduleController.parseClockTimeMinutes(talkTime));
});


test('Test_ResolveDayPlannerTimelineStartMinutes_TestEmpty_ExpectNull', () => {
   const hours = {};
   const itinerary = {};

   const minutes = DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes(hours, itinerary);

   assert.equal(minutes, null);
});


test('Test_BuildArrivalTimeBounds_TestHours_ExpectBounds', () => {
   const earlyAdmissionTime = TIME_09_00;
   const lastAdmissionTime = ZooClockTimeHelper.timeKeyString(18, 0);
   const hours = {
      earlyAdmissionTime,
      openTime: TIME_09_30,
      lastAdmissionTime,
   };

   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(hours);

   assert.equal(bounds.minMinutes, DayPlannerScheduleController.parseClockTimeMinutes(earlyAdmissionTime));
   assert.equal(bounds.maxMinutes, DayPlannerScheduleController.parseClockTimeMinutes(lastAdmissionTime));
   assert.equal(bounds.minScheduleTime, earlyAdmissionTime);
   assert.equal(bounds.maxScheduleTime, lastAdmissionTime);
});


test('Test_BuildArrivalTimeBounds_TestEarlyWildEncounter_ExpectFloorAtEncounterStart', () => {
   const openTime = TIME_09_30;
   const encounterStartTime = TIME_08_45;
   const hours = {
      openTime,
      lastAdmissionTime: TIME_15_30,
   };
   const itinerary = {
      wildEncounters: [{ start_time: encounterStartTime }],
   };

   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(hours, itinerary);

   assert.equal(bounds.minMinutes, DayPlannerScheduleController.parseClockTimeMinutes(encounterStartTime));
   assert.equal(bounds.minScheduleTime, encounterStartTime);
});


test('Test_BuildArrivalTimeBounds_TestSavedArrivalBeforeOpen_ExpectFloorAtSavedArrival', () => {
   const arrivalTime = ZooClockTimeHelper.timeKeyString(8, 44);
   const hours = {
      openTime: TIME_09_30,
      lastAdmissionTime: TIME_15_30,
   };
   const itinerary = {
      arrivalTime,
      wildEncounters: [{ start_time: TIME_08_45 }],
   };

   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(hours, itinerary);

   assert.equal(bounds.minScheduleTime, arrivalTime);
});


test('Test_BuildArrivalTimeBounds_TestNoEarlyItem_ExpectZooFloor', () => {
   const openTime = TIME_09_30;
   const hours = {
      openTime,
      lastAdmissionTime: TIME_15_30,
   };
   const itinerary = {
      guardiansTalks: [{ start_time: TIME_11_00 }],
   };

   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(hours, itinerary);

   assert.equal(bounds.minScheduleTime, openTime);
});


test('Test_BuildArrivalTimeBounds_TestInvertedHours_ExpectNull', () => {
   const hours = {
      openTime: TIME_10_00,
      lastAdmissionTime: TIME_09_00,
   };

   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(hours);

   assert.equal(bounds, null);
});


test('Test_BuildDepartureTimeBounds_TestHours_ExpectBounds', () => {
   const openTime = TIME_09_30;
   const closeTime = TIME_19_00;
   const hours = { openTime, closeTime };

   const bounds = DayPlannerScheduleController.buildDepartureTimeBounds(hours);

   assert.equal(bounds.minMinutes, DayPlannerScheduleController.parseClockTimeMinutes(openTime));
   assert.equal(bounds.maxMinutes, DayPlannerScheduleController.parseClockTimeMinutes(closeTime));
});


test('Test_BuildDepartureTimeBounds_TestInvertedHours_ExpectNull', () => {
   const hours = {
      openTime: TIME_19_00,
      closeTime: TIME_09_00,
   };

   const bounds = DayPlannerScheduleController.buildDepartureTimeBounds(hours);

   assert.equal(bounds, null);
});


test('Test_IsArrivalTimeWithinBounds_TestDelegates_ExpectTrue', () => {
   const original = DayPlannerScheduleHelper.isTimeWithinBounds;
   const calls = [];
   const timeValue = TIME_10_00;
   const bounds = { minMinutes: 9 * 60, maxMinutes: 18 * 60 };
   DayPlannerScheduleHelper.isTimeWithinBounds = (...args) => {
      calls.push(args);
      return true;
   };

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleHelper.isTimeWithinBounds = original;
   });

   const isWithin = DayPlannerScheduleController.isArrivalTimeWithinBounds(timeValue, bounds);

   assert.equal(isWithin, true);
   assert.deepEqual(calls.at(Position.FIRST), [timeValue, bounds]);
});


test('Test_IsDepartureTimeWithinBounds_TestDelegates_ExpectTrue', () => {
   const original = DayPlannerScheduleHelper.isTimeWithinBounds;
   const timeValue = TIME_16_00;
   const bounds = { minMinutes: 9 * 60, maxMinutes: 18 * 60 };
   DayPlannerScheduleHelper.isTimeWithinBounds = () => true;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleHelper.isTimeWithinBounds = original;
   });

   const isWithin = DayPlannerScheduleController.isDepartureTimeWithinBounds(timeValue, bounds);

   assert.equal(isWithin, true);
});


test('Test_AreItineraryScheduleTimesOrdered_TestArrivalBeforeDeparture_ExpectTrue', () => {
   const arrivalTime = TIME_10_00;
   const departureTime = TIME_16_00;

   const isOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered(
      arrivalTime,
      departureTime
   );

   assert.equal(isOrdered, true);
});


test('Test_AreItineraryScheduleTimesOrdered_TestArrivalAfterDeparture_ExpectFalse', () => {
   const arrivalTime = TIME_16_00;
   const departureTime = TIME_10_00;

   const isOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered(
      arrivalTime,
      departureTime
   );

   assert.equal(isOrdered, false);
});


test('Test_AreItineraryScheduleTimesOrdered_TestInvalidArrival_ExpectTrue', () => {
   const arrivalTime = 'bad';
   const departureTime = TIME_10_00;

   const isOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered(
      arrivalTime,
      departureTime
   );

   assert.equal(isOrdered, true);
});


test('Test_ResolveArrivalTimeValidationError_TestOutOfBounds_ExpectArrivalError', () => {
   const originalArrival = DayPlannerScheduleController.isArrivalTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   const arrivalTimeInvalid = 'arrival bad';
   DayPlannerScheduleController.isArrivalTimeWithinBounds = () => false;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => true;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isArrivalTimeWithinBounds = originalArrival;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveArrivalTimeValidationError(
      ZooClockTimeHelper.timeKeyString(8, 0),
      {},
      TIME_16_00,
      { arrivalTimeInvalid }
   );

   assert.equal(error, arrivalTimeInvalid);
});


test('Test_ResolveArrivalTimeValidationError_TestOrder_ExpectOrderError', () => {
   const originalArrival = DayPlannerScheduleController.isArrivalTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   const timeOrderInvalid = 'order bad';
   DayPlannerScheduleController.isArrivalTimeWithinBounds = () => true;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => false;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isArrivalTimeWithinBounds = originalArrival;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveArrivalTimeValidationError(
      ZooClockTimeHelper.timeKeyString(17, 0),
      {},
      TIME_16_00,
      { timeOrderInvalid }
   );

   assert.equal(error, timeOrderInvalid);
});


test('Test_ResolveArrivalTimeValidationError_TestValid_ExpectNull', () => {
   const originalArrival = DayPlannerScheduleController.isArrivalTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   DayPlannerScheduleController.isArrivalTimeWithinBounds = () => true;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => true;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isArrivalTimeWithinBounds = originalArrival;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveArrivalTimeValidationError(
      TIME_10_00,
      {},
      TIME_16_00,
      {}
   );

   assert.equal(error, null);
});


test('Test_ResolveDepartureTimeValidationError_TestOutOfBounds_ExpectDepartureError', () => {
   const originalDeparture = DayPlannerScheduleController.isDepartureTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   const departureTimeInvalid = 'departure bad';
   DayPlannerScheduleController.isDepartureTimeWithinBounds = () => false;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => true;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isDepartureTimeWithinBounds = originalDeparture;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveDepartureTimeValidationError(
      ZooClockTimeHelper.timeKeyString(20, 0),
      {},
      TIME_10_00,
      { departureTimeInvalid }
   );

   assert.equal(error, departureTimeInvalid);
});


test('Test_ResolveDepartureTimeValidationError_TestOrder_ExpectAfterArrivalError', () => {
   const originalDeparture = DayPlannerScheduleController.isDepartureTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   const departureTimeAfterArrivalInvalid = 'after arrival';
   DayPlannerScheduleController.isDepartureTimeWithinBounds = () => true;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => false;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isDepartureTimeWithinBounds = originalDeparture;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveDepartureTimeValidationError(
      TIME_09_00,
      {},
      TIME_10_00,
      { departureTimeAfterArrivalInvalid }
   );

   assert.equal(error, departureTimeAfterArrivalInvalid);
});


test('Test_ResolveDepartureTimeValidationError_TestValid_ExpectNull', () => {
   const originalDeparture = DayPlannerScheduleController.isDepartureTimeWithinBounds;
   const originalOrdered = DayPlannerScheduleController.areItineraryScheduleTimesOrdered;
   DayPlannerScheduleController.isDepartureTimeWithinBounds = () => true;
   DayPlannerScheduleController.areItineraryScheduleTimesOrdered = () => true;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduleController.isDepartureTimeWithinBounds = originalDeparture;
      DayPlannerScheduleController.areItineraryScheduleTimesOrdered = originalOrdered;
   });

   const error = DayPlannerScheduleController.resolveDepartureTimeValidationError(
      TIME_16_00,
      {},
      TIME_10_00,
      {}
   );

   assert.equal(error, null);
});


test('Test_BuildHalfHourSlotStarts_TestNullStart_ExpectEmpty', () => {
   const startMinutes = null;
   const endMinutes = 10 * 60;

   const slots = DayPlannerScheduleController.buildHalfHourSlotStarts(startMinutes, endMinutes);

   assert.deepEqual(slots, []);
});


test('Test_BuildHalfHourSlotStarts_TestEqualRange_ExpectEmpty', () => {
   const minutes = 10 * 60;

   const slots = DayPlannerScheduleController.buildHalfHourSlotStarts(minutes, minutes);

   assert.deepEqual(slots, []);
});


test('Test_BuildHalfHourSlotStarts_TestOffsetOpen_ExpectSlots', () => {
   const startMinutes = 9 * 60 + 15;
   const endMinutes = 11 * 60;

   const slots = DayPlannerScheduleController.buildHalfHourSlotStarts(startMinutes, endMinutes);

   assert.equal(slots.at(Position.FIRST), startMinutes);
   assert.ok(slots.includes(9 * 60 + 30));
   assert.ok(slots.includes(10 * 60));
   assert.ok(slots.includes(10 * 60 + 30));
   assert.equal(
      slots.every((slot) => slot < endMinutes || slot === startMinutes),
      true
   );
   assert.equal(
      slots.at(Position.LAST),
      Math.floor((endMinutes - 1) / TimelineLayoutConstants.TIMELINE_SLOT_MINUTES)
         * TimelineLayoutConstants.TIMELINE_SLOT_MINUTES
   );
});


test('Test_BuildHalfHourSlotStarts_TestHalfHourOpen_ExpectSlots', () => {
   const startMinutes = 9 * 60;
   const endMinutes = 10 * 60 + 30;

   const slots = DayPlannerScheduleController.buildHalfHourSlotStarts(startMinutes, endMinutes);

   assert.deepEqual(slots, [startMinutes, startMinutes + TimelineLayoutConstants.TIMELINE_SLOT_MINUTES, 10 * 60]);
});
