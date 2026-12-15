import assert from 'node:assert/strict';
import { test } from 'node:test';

import { DayPlannerScheduleController } from '../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { DateSelectorTimeFields } from '../../../../scripts/itinerary/selectors/dateSelectorTimeFields.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const _openTime = ZooClockTimeHelper.displayString(9, 30);
const _closeTime = ZooClockTimeHelper.displayString(18, 0);
const _lastAdmissionTime = ZooClockTimeHelper.displayString(17, 0);
const _zooHours = {
   openTime: _openTime,
   closeTime: _closeTime,
   lastAdmissionTime: _lastAdmissionTime,
};
const _arrivalTime = ZooClockTimeHelper.displayString(10, 0);
const _departureTime = ZooClockTimeHelper.displayString(16, 0);
const _afterCloseTime = ZooClockTimeHelper.displayString(19, 0);
const _earlyArrivalTime = ZooClockTimeHelper.displayString(8, 44);
const _earlyEncounterItinerary = {
   arrivalTime: _earlyArrivalTime,
   wildEncounters: [{ start_time: ZooClockTimeHelper.timeKeyString(8, 45) }],
};


test('Test_BuildTimePickerOptions_TestMissingBounds_ExpectEmpty', () => {
   const options = DateSelectorTimeFields.buildTimePickerOptions(null);

   assert.deepEqual(options, {});
});


test('Test_BuildTimePickerOptions_TestBounds_ExpectMinMax', () => {
   const bounds = DayPlannerScheduleController.buildArrivalTimeBounds(_zooHours);

   const options = DateSelectorTimeFields.buildTimePickerOptions(bounds);

   assert.deepEqual(options, {
      minTime: bounds.minClockTime,
      maxTime: bounds.maxClockTime,
   });
});


test('Test_ResolveVisitTimesValidationIssue_TestNullHours_ExpectNull', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue('', '', null);

   assert.equal(issue, null);
});


test('Test_ResolveVisitTimesValidationIssue_TestOrdered_ExpectNull', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
      _arrivalTime,
      _departureTime,
      _zooHours
   );

   assert.equal(issue, null);
});


test('Test_ResolveVisitTimesValidationIssue_TestReversedArrival_ExpectTimeOrderOnArrival', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
      _departureTime,
      _arrivalTime,
      _zooHours
   );

   assert.deepEqual(issue, {
      message: Strings.itinerary.errors.timeOrderInvalid,
      inputIndex: DateSelectorTimeFields.ARRIVAL_INPUT_INDEX,
   });
});


test('Test_ResolveVisitTimesValidationIssue_TestLateDeparture_ExpectDepartureInvalidOnDeparture', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
      _arrivalTime,
      _afterCloseTime,
      _zooHours
   );

   assert.deepEqual(issue, {
      message: Strings.itinerary.dayPlanner.departureTimeInvalid,
      inputIndex: DateSelectorTimeFields.DEPARTURE_INPUT_INDEX,
   });
});


test('Test_ResolveVisitTimesValidationIssue_TestEarlyArrivalWithoutItinerary_ExpectArrivalInvalid', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
      _earlyArrivalTime,
      _departureTime,
      _zooHours
   );

   assert.deepEqual(issue, {
      message: Strings.itinerary.dayPlanner.arrivalTimeInvalid,
      inputIndex: DateSelectorTimeFields.ARRIVAL_INPUT_INDEX,
   });
});


test('Test_ResolveVisitTimesValidationIssue_TestEarlyArrivalWithEarlyEncounter_ExpectNull', () => {
   const issue = DateSelectorTimeFields.resolveVisitTimesValidationIssue(
      _earlyArrivalTime,
      _departureTime,
      _zooHours,
      _earlyEncounterItinerary
   );

   assert.equal(issue, null);
});


test('Test_ShowVisitTimesValidationIssue_TestDepartureIssue_ExpectBubbleOnDepartureWrap', () => {
   const containerEl = createDomNode('div', 'itin-date-time-fields');
   const arrivalWrap = createDomNode('div', 'itinerary-day-time-input-wrap');
   const departureWrap = createDomNode('div', 'itinerary-day-time-input-wrap');
   const shown = [];
   const anchors = [];
   const issue = {
      message: Strings.itinerary.dayPlanner.departureTimeInvalid,
      inputIndex: DateSelectorTimeFields.DEPARTURE_INPUT_INDEX,
   };
   containerEl.appendChild(arrivalWrap);
   containerEl.appendChild(departureWrap);

   const bubble = DateSelectorTimeFields.showVisitTimesValidationIssue(
      containerEl,
      issue,
      ({ anchorEl }) => {
         anchors.push(anchorEl);
         return { show: (message) => shown.push(message) };
      }
   );

   assert.deepEqual(anchors, [departureWrap]);
   assert.deepEqual(shown, [issue.message]);
   assert.equal(typeof bubble.show, 'function');
});


test('Test_Mount_TestMissingContainer_ExpectNoOp', () => {
   assert.doesNotThrow(() => {
      DateSelectorTimeFields.mount();
   });
});


test('Test_Mount_TestContainer_ExpectTimeInputs', () => {
   const containerEl = createDomNode('div', 'itin-date-time-fields');
   const labels = [];

   DateSelectorTimeFields.mount({
      containerEl,
      arrivalTime: _arrivalTime,
      departureTime: _departureTime,
      zooHours: _zooHours,
      makeTimeInput: ({ label }) => {
         labels.push(label);
         return createDomNode('label', 'itinerary-day-time-control', label);
      },
   });

   assert.deepEqual(labels, [
      Strings.itinerary.dayPlanner.arrivalInputLabel,
      Strings.itinerary.dayPlanner.departureInputLabel,
   ]);
   assert.equal(containerEl.children.length, 2);
});


test('Test_Mount_TestValidationCallbacks_ExpectArrivalAndDepartureChecks', () => {
   const containerEl = createDomNode('div', 'itin-date-time-fields');
   const timeConfigs = [];
   const dayPlannerStrings = Strings.itinerary.dayPlanner;

   DateSelectorTimeFields.mount({
      containerEl,
      arrivalTime: _arrivalTime,
      departureTime: _departureTime,
      zooHours: _zooHours,
      makeTimeInput: (config) => {
         timeConfigs.push(config);
         return createDomNode('label', 'itinerary-day-time-control', config.label);
      },
      getArrivalTime: () => _arrivalTime,
      getDepartureTime: () => _departureTime,
   });

   const arrivalConfig = timeConfigs.at(Position.FIRST);
   const departureConfig = timeConfigs.at(Position.SECOND);

   const isArrivalValid = arrivalConfig.validateTime(_arrivalTime);
   const arrivalInvalidMessage = arrivalConfig.resolveInvalidMessage(_closeTime);
   const isDepartureValid = departureConfig.validateTime(_departureTime);
   const departureInvalidMessage = departureConfig.resolveInvalidMessage(_openTime);

   assert.equal(isArrivalValid, true);
   assert.equal(arrivalInvalidMessage, dayPlannerStrings.arrivalTimeInvalid);
   assert.equal(isDepartureValid, true);
   assert.equal(
      departureInvalidMessage,
      dayPlannerStrings.departureTimeAfterArrivalInvalid
   );
});


test('Test_Mount_TestReversedArrival_ExpectTimeOrderInvalid', () => {
   const containerEl = createDomNode('div', 'itin-date-time-fields');
   const timeConfigs = [];

   DateSelectorTimeFields.mount({
      containerEl,
      arrivalTime: _arrivalTime,
      departureTime: _departureTime,
      zooHours: _zooHours,
      makeTimeInput: (config) => {
         timeConfigs.push(config);
         return createDomNode('label', 'itinerary-day-time-control', config.label);
      },
      getArrivalTime: () => _arrivalTime,
      getDepartureTime: () => _departureTime,
   });

   const arrivalConfig = timeConfigs.at(Position.FIRST);
   const reversedArrivalTime = _departureTime;

   const isArrivalValid = arrivalConfig.validateTime(reversedArrivalTime);
   const arrivalInvalidMessage = arrivalConfig.resolveInvalidMessage(reversedArrivalTime);

   assert.equal(isArrivalValid, false);
   assert.equal(arrivalInvalidMessage, Strings.itinerary.errors.timeOrderInvalid);
});


test('Test_Mount_TestEarlyEncounterItinerary_ExpectEarlyArrivalValid', () => {
   const containerEl = createDomNode('div', 'itin-date-time-fields');
   const timeConfigs = [];

   DateSelectorTimeFields.mount({
      containerEl,
      arrivalTime: _earlyArrivalTime,
      departureTime: _departureTime,
      zooHours: _zooHours,
      itinerary: _earlyEncounterItinerary,
      makeTimeInput: (config) => {
         timeConfigs.push(config);
         return createDomNode('label', 'itinerary-day-time-control', config.label);
      },
   });

   const arrivalConfig = timeConfigs.at(Position.FIRST);

   assert.equal(arrivalConfig.validateTime(_earlyArrivalTime), true);
   assert.equal(
      arrivalConfig.timePickerOptions.minTime,
      DayPlannerScheduleController.buildArrivalTimeBounds(
         _zooHours,
         _earlyEncounterItinerary
      ).minClockTime
   );
});
