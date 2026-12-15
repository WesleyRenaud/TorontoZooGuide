import assert from 'node:assert/strict';
import test from 'node:test';

import { DayPlannerController } from '../../../../../scripts/itinerary/panel/components/dayPlannerController.js';
import { DayPlannerScheduleController } from '../../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { ItineraryPanelHelper } from '../../../../../scripts/itinerary/panel/itineraryPanelHelper.js';
import { ItineraryTimeView } from '../../../../../scripts/itinerary/panel/components/itineraryTimeView.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const CLEAR_ARRIVAL = 'Clear arrival';
const CLEAR_DEPARTURE = 'Clear departure';
const TIME_09_00 = ZooClockTimeHelper.timeKeyString(9, 0);
const TIME_18_00 = ZooClockTimeHelper.timeKeyString(18, 0);

function _createElement(tag, className, text) {
   const el = document.createElement(tag);
   if (className) el.className = className;
   if (text != null) el.textContent = text;
   return el;
}

installDomTestHooks();


test('Test_MakeDayPlannerControls_TestArrivalAndDeparture_ExpectWiredInputs', () => {
   const originalEl = ItineraryPanelHelper.el;
   const originalArrivalBounds = DayPlannerScheduleController.buildArrivalTimeBounds;
   const originalDepartureBounds = DayPlannerScheduleController.buildDepartureTimeBounds;
   const originalArrivalError = DayPlannerScheduleController.resolveArrivalTimeValidationError;
   const originalDepartureError = DayPlannerScheduleController.resolveDepartureTimeValidationError;
   const originalTimeInput = ItineraryTimeView.makeItineraryTimeInput;
   const visitDate = VisitDateValidator.isoDateString(2026, 6, 1);
   const arrivalTime = ZooClockTimeHelper.timeKeyString(10, 0);
   const departureTime = ZooClockTimeHelper.timeKeyString(16, 0);
   const arrivalLabel = 'Arrival';
   const departureLabel = 'Departure';
   const arrivalError = 'arrival bad';
   const timeConfigs = [];
   const arrivalBoundsArgs = [];
   const itinerary = { arrivalTime, departureTime };

   ItineraryPanelHelper.el = _createElement;
   DayPlannerScheduleController.buildArrivalTimeBounds = (...args) => {
      arrivalBoundsArgs.push(args);
      return { min: TIME_09_00 };
   };
   DayPlannerScheduleController.buildDepartureTimeBounds = () => ({ max: TIME_18_00 });
   DayPlannerScheduleController.resolveArrivalTimeValidationError = () => arrivalError;
   DayPlannerScheduleController.resolveDepartureTimeValidationError = () => null;
   ItineraryTimeView.makeItineraryTimeInput = (config) => {
      timeConfigs.push(config);
      return _createElement('div', 'time-input');
   };

   using cleanup = deferCleanup(() => {
      ItineraryPanelHelper.el = originalEl;
      DayPlannerScheduleController.buildArrivalTimeBounds = originalArrivalBounds;
      DayPlannerScheduleController.buildDepartureTimeBounds = originalDepartureBounds;
      DayPlannerScheduleController.resolveArrivalTimeValidationError = originalArrivalError;
      DayPlannerScheduleController.resolveDepartureTimeValidationError = originalDepartureError;
      ItineraryTimeView.makeItineraryTimeInput = originalTimeInput;
   });

   const controls = DayPlannerController.makeDayPlannerControls(
      visitDate,
      itinerary,
      {
         onArrivalTimeChange: () => {},
         onDepartureTimeChange: () => {},
      },
      {
         arrivalInputLabel: arrivalLabel,
         departureInputLabel: departureLabel,
         clearArrivalTimeAria: CLEAR_ARRIVAL,
         clearDepartureTimeAria: CLEAR_DEPARTURE,
         arrivalTimeInvalid: 'Arrival invalid',
         departureTimeInvalid: 'Departure invalid',
      },
      { open: TIME_09_00, close: TIME_18_00 }
   );
   const arrivalConfig = timeConfigs.at(Position.FIRST);
   const departureConfig = timeConfigs.at(Position.SECOND);

   assert.equal(controls.className, 'itinerary-day-module-controls');
   assert.equal(controls.children.at(Position.FIRST).textContent, visitDate);
   assert.equal(timeConfigs.length, 2);
   assert.equal(arrivalBoundsArgs.at(Position.FIRST).at(Position.SECOND), itinerary);
   assert.equal(arrivalConfig.label, arrivalLabel);
   assert.equal(arrivalConfig.value, arrivalTime);
   assert.equal(arrivalConfig.validateTime(arrivalTime), false);
   assert.equal(arrivalConfig.resolveInvalidMessage(arrivalTime), arrivalError);
   assert.equal(departureConfig.label, departureLabel);
   assert.equal(departureConfig.validateTime(departureTime), true);
});


test('Test_MakeDayPlannerControls_TestEmptyDate_ExpectOmitsDateLabel', () => {
   const originalEl = ItineraryPanelHelper.el;
   const originalArrivalBounds = DayPlannerScheduleController.buildArrivalTimeBounds;
   const originalDepartureBounds = DayPlannerScheduleController.buildDepartureTimeBounds;
   const originalTimeInput = ItineraryTimeView.makeItineraryTimeInput;

   ItineraryPanelHelper.el = _createElement;
   DayPlannerScheduleController.buildArrivalTimeBounds = () => null;
   DayPlannerScheduleController.buildDepartureTimeBounds = () => null;
   ItineraryTimeView.makeItineraryTimeInput = () => _createElement('div', 'time-input');

   using cleanup = deferCleanup(() => {
      ItineraryPanelHelper.el = originalEl;
      DayPlannerScheduleController.buildArrivalTimeBounds = originalArrivalBounds;
      DayPlannerScheduleController.buildDepartureTimeBounds = originalDepartureBounds;
      ItineraryTimeView.makeItineraryTimeInput = originalTimeInput;
   });

   const controls = DayPlannerController.makeDayPlannerControls(
      '',
      {},
      {},
      {
         arrivalInputLabel: 'Arrival',
         departureInputLabel: 'Departure',
         clearArrivalTimeAria: CLEAR_ARRIVAL,
         clearDepartureTimeAria: CLEAR_DEPARTURE,
      },
      {}
   );

   assert.equal(controls.querySelector('.itinerary-day-module-date'), null);
   assert.equal(controls.querySelectorAll('.time-input').length, 2);
});
