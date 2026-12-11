import assert from 'node:assert/strict';
import test, { mock } from 'node:test';

import { DayPlannerBuilder } from '../../../../../scripts/itinerary/panel/components/dayPlannerBuilder.js';
import { DayPlannerView } from '../../../../../scripts/itinerary/panel/components/dayPlannerView.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { TimelineLayoutConstants } from '../../../../../scripts/shared/timelineLayoutConstants.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { Strings } from '../../../../../scripts/strings.js';
import {
   EMPTY_ITINERARY,
   TEST_ITINERARY_CONFIG,
   allTextFor,
   boundaryMarkerByLabel,
   boundaryMarkerStripByLabel,
   createNode,
   documentListeners,
   installPanelRowsTestHooks,
   imageSrcFor,
   timelineScheduledPillTexts,
} from '../../../helpers/panelRowsTestSetup.mjs';
import {
   GuardiansTalkScheduleItemKey,
} from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import {
   TransportationScheduleItemKey,
} from '../../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';
import {
   WildEncounterScheduleItemKey,
} from '../../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { ScheduleItemKind } from '../../../../../scripts/shared/enums/scheduleItemKind.js';


installPanelRowsTestHooks();


const transportationName = 'Zoomobile';


const zooHours = {
   date: '2026-06-20',
   openTime: '09:30',
   lastAdmissionTime: '18:00',
   closeTime: '19:00',
};


test('Test_MakeDayPlannerPreview_TestArgs_ExpectDelegatesToView', () => {
   const original = DayPlannerView.makeDayPlannerPreview;
   const hours = 'hours';
   const itinerary = { date: '2026-06-15' };
   const handlers = { onArrival: 1 };
   const preview = { preview: true };
   const calls = [];

   DayPlannerView.makeDayPlannerPreview = (...args) => {
      calls.push(args);
      return preview;
   };

   using cleanup = deferCleanup(() => {
      DayPlannerView.makeDayPlannerPreview = original;
   });

   const result = DayPlannerBuilder.makeDayPlannerPreview(hours, itinerary, handlers);

   assert.equal(result, preview);
   assert.deepEqual(calls, [[hours, itinerary, handlers]]);
});


test('Test_MakeDayPlannerPreview_TestEarlyAdmissionAvailable_ExpectEarlyAndOpenLabels', () => {
   const earlyAdmissionTime = '09:00';
   const openTime = '09:30';
   const zooHours = {
      date: '2026-06-20',
      earlyAdmissionTime,
      openTime,
      lastAdmissionTime: '18:00',
      closeTime: '19:00',
   };

   const planner = DayPlannerBuilder.makeDayPlannerPreview(zooHours, EMPTY_ITINERARY);
   const text = allTextFor(planner);

   assert.match(text, new RegExp(ZooClockTimeHelper.formatClockTime(earlyAdmissionTime)));
   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.earlyAdmissionLabel));
   assert.match(text, new RegExp(ZooClockTimeHelper.formatClockTime(openTime)));
   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.openLabel));
});


test('Test_MakeDayPlannerPreview_TestArrivalMarkerRemove_ExpectArrivalCleared', () => {
   const arrivalRemovals = [];
   const arrivalLabel = Strings.itinerary.dayPlanner.arrivalLabel;

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime: '09:45',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      },
      {
         onArrivalTimeChange: (value) => {
            arrivalRemovals.push(value);
         },
      }
   );
   const arrivalMarker = boundaryMarkerByLabel(planner, arrivalLabel);
   const openPill = [...planner.querySelectorAll('.itinerary-day-time-boundary-label')].find((label) => (
      allTextFor(label).includes(Strings.itinerary.dayPlanner.openLabel)
   ));

   assert.ok(arrivalMarker?.classList.contains('itinerary-day-boundary-marker--with-menu'));
   assert.equal(arrivalMarker?.attributes?.['data-boundary-marker-kind'], 'arrival');
   assert.equal(arrivalMarker?.attributes?.['aria-label'], arrivalLabel);
   assert.ok(openPill);

   arrivalMarker?.querySelector('.itinerary-day-open-pill-menu-item')?.click();

   assert.deepEqual(arrivalRemovals, ['']);
});


test('Test_Day_TestDayPlannerHeaderClearButtonsRemoveArrivalAnd_ExpectOk', async () => {
   const arrivalChanges = [];
   const departureChanges = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime: '09:45',
         departureTime: '17:15',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      },
      {
         onArrivalTimeChange: async (value) => {
            arrivalChanges.push(value);
         },
         onDepartureTimeChange: async (value) => {
            departureChanges.push(value);
         },
      }
   );
   const clearButtons = [...planner.querySelectorAll('.itinerary-day-time-clear-btn')];

   assert.equal(clearButtons.length, Position.THIRD);
   assert.equal(
      clearButtons.at(Position.FIRST).attributes?.['aria-label'],
      Strings.itinerary.dayPlanner.clearArrivalTimeAria
   );
   assert.equal(
      clearButtons.at(Position.SECOND).attributes?.['aria-label'],
      Strings.itinerary.dayPlanner.clearDepartureTimeAria
   );

   clearButtons.at(Position.FIRST).click();
   await Promise.resolve();
   clearButtons.at(Position.SECOND).click();
   await Promise.resolve();

   assert.deepEqual(arrivalChanges, ['']);
   assert.deepEqual(departureChanges, ['']);
});


test('Test_Day_TestDayPlannerHeaderDisablesClearButtonsWhenTimes_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      },
      {
         onArrivalTimeChange: () => {},
         onDepartureTimeChange: () => {},
      }
   );
   const clearButtons = [...planner.querySelectorAll('.itinerary-day-time-clear-btn')];

   assert.equal(clearButtons.length, Position.THIRD);
   assert.ok(clearButtons.every((button) => button.disabled));
});


test('Test_Day_TestDayPlannerDepartureInputRejectsInvalidPickerValue_ExpectOk', async (t) => {
   mock.timers.enable({ apis: ['setTimeout'] });
   t.after(() => {
      mock.timers.reset();
   });

   const departureChanges = [];
   const pickerInstances = [];

   window.flatpickr = (input, options = {}) => {
      const instance = {
         input,
         isOpen: true,
         calendarContainer: createNode('div', 'flatpickr-calendar'),
         closeCalled: false,
         clear() {
            input.value = '';
         },
         close() {
            instance.closeCalled = true;
            instance.isOpen = false;
            options.onClose?.([], '', instance);
         },
         setDate(value) {
            input.value = value;
         },
      };

      pickerInstances.push(instance);
      options.onReady?.([], input.value, instance);
      options.onOpen?.([], input.value, instance);

      return instance;
   };

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         departureTime: '18:30',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      },
      {
         onDepartureTimeChange: async (value) => {
            departureChanges.push(value);
         },
      }
   );
   const inputs = [...planner.querySelectorAll('.itinerary-day-time-input')];
   const departureInput = inputs.at(Position.SECOND);
   const outsideTarget = createNode('button');
   const invalidDeparture = '8:00 PM';
   const restoredDeparture = ZooClockTimeHelper.formatClockTime('18:30');

   departureInput.value = invalidDeparture;
   documentListeners.get('mousedown')?.forEach((handler) => {
      handler({ target: outsideTarget });
   });
   await Promise.resolve();

   assert.deepEqual(departureChanges, []);
   assert.equal(pickerInstances.at(Position.SECOND)?.closeCalled, true);
   assert.equal(departureInput.value, restoredDeparture);

   mock.timers.tick(TimelineLayoutConstants.DAY_PLANNER_ACTION_FEEDBACK_DISMISS_MS);
});


test('Test_Departure_TestDepartureMarkerRemoveMenuClearsDepartureTimeThrough_ExpectOk', () => {
   const departureRemovals = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-15',
         openTime: '09:30',
         lastAdmissionTime: '17:00',
         closeTime: '18:00',
      },
      {
         departureTime: '17:15',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      },
      {
         onDepartureTimeChange: (value) => {
            departureRemovals.push(value);
         },
      }
   );
   const departureMarker = boundaryMarkerByLabel(planner, 'Departure');

   assert.ok(departureMarker?.classList.contains('itinerary-day-boundary-marker--with-menu'));
   assert.equal(departureMarker?.attributes?.['data-boundary-marker-kind'], 'departure');
   assert.equal(departureMarker?.attributes?.['aria-label'], 'Departure');

   departureMarker?.querySelector('.itinerary-day-open-pill-menu-item')?.click();

   assert.deepEqual(departureRemovals, ['']);
});


test('Test_Day_TestDayPlannerKeepsScheduledItemsVisibleWhenThey_ExpectOk', () => {
   const capybaraName = 'Capybara';
   const arrivalTime = '09:30';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: arrivalTime,
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime,
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: capybaraName,
               exhibit: 'Indo-Malaya',
               start_time: arrivalTime,
               end_time: '09:45',
            },
         ],
      }
   );
   const arrivalStrip = boundaryMarkerStripByLabel(planner, Strings.itinerary.dayPlanner.arrivalLabel);
   const capybaraPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes(capybaraName)
   ));
   const capybaraStrip = capybaraPill?.parentElement;

   assert.ok(arrivalStrip);
   assert.ok(capybaraPill);
   assert.equal(capybaraStrip?.attributes?.['data-scheduled-column'], 'true');
   assert.equal(capybaraStrip?.attributes?.['data-offset-fraction'], undefined);
   assert.equal(arrivalStrip?.attributes?.['data-visit-boundary-placement'], 'ends-at-anchor');
   assert.notEqual(arrivalStrip, capybaraStrip);
});


test('Test_Day_TestDayPlannerStacksDepartureMarkerAndClosePills_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-15',
         openTime: '09:30',
         lastAdmissionTime: '17:00',
         closeTime: '18:00',
      },
      {
         departureTime: '18:00',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      }
   );
   const closeTime = ZooClockTimeHelper.formatClockTime('18:00');
   const timeCells = planner.querySelectorAll('.itinerary-day-time');
   const closeTimeCells = [...timeCells].filter((cell) => (
      cell.querySelector('.itinerary-day-time-label')?.textContent === closeTime
   ));
   const departureStrip = boundaryMarkerStripByLabel(planner, 'Departure');

   assert.equal(closeTimeCells.length, Position.SECOND);
   assert.match(allTextFor(closeTimeCells.at(Position.FIRST)), new RegExp(Strings.itinerary.dayPlanner.closeLabel));
   assert.ok(departureStrip);
   assert.equal(
      departureStrip.querySelectorAll('.itinerary-day-boundary-marker').length,
      Position.SECOND
   );
   assert.equal(departureStrip.attributes?.['data-visit-boundary-placement'], 'starts-at-anchor');
});


test('Test_Day_TestDayPlannerPositionsOffSlotArrivalAndDeparture_ExpectOk', () => {
   const arrivalTime = '09:45';
   const departureTime = '17:15';
   const offsetFraction = '0.5';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime,
         departureTime,
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      }
   );
   const timeLabels = [...planner.querySelectorAll('.itinerary-day-time-label')].map(
      (cell) => cell.textContent
   );
   const arrivalStrip = boundaryMarkerStripByLabel(planner, Strings.itinerary.dayPlanner.arrivalLabel);
   const departureStrip = boundaryMarkerStripByLabel(planner, 'Departure');

   assert.ok(!timeLabels.includes(ZooClockTimeHelper.formatClockTime(arrivalTime)));
   assert.ok(!timeLabels.includes(ZooClockTimeHelper.formatClockTime(departureTime)));
   assert.ok(boundaryMarkerByLabel(planner, Strings.itinerary.dayPlanner.arrivalLabel));
   assert.ok(boundaryMarkerByLabel(planner, 'Departure'));
   assert.equal(arrivalStrip?.attributes?.['data-offset-fraction'], offsetFraction);
   assert.equal(departureStrip?.attributes?.['data-offset-fraction'], offsetFraction);
});


test('Test_Scheduled_TestScheduledGenericEventPillRendersOnTheTimeline_ExpectOk', () => {
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         events: [
            {
               event_type: 'lunch',
               start_time: '12:00 PM',
               end_time: '12:40 PM',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const lunchPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes('Lunch')
   ));

   assert.ok(lunchPill);
   assert.ok(lunchPill.classList.contains('itinerary-day-scheduled-pill--with-menu'));
   assert.ok(lunchPill.classList.contains('itinerary-day-scheduled-pill--extended'));
   assert.equal(
      lunchPill.querySelector('.itinerary-day-scheduled-pill-label')?.className.includes('species-link'),
      false
   );
   assert.equal(
      lunchPill.querySelector('.itinerary-day-scheduled-pill-time-range'),
      null
   );
   lunchPill?.querySelector('.itinerary-day-open-pill-menu-item')?.click();
   assert.deepEqual(removeCalls, [{
      itemType: 'lunch',
      key: '',
   }]);
});


test('Test_Scheduled_TestScheduledGuardiansTalkRendersAsTimelineEventCard_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: 'Amur Tiger',
               location: 'Eurasia Wilds',
               start_time: '1:30 PM',
               end_time: '2:00 PM',
               maximum_duration: 30,
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const tigerEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      allTextFor(event).includes('Amur Tiger')
   ));
   const eventCard = tigerEvent?.querySelector('.itinerary-day-event-card');
   const menuItems = [
      ...(eventCard?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];

   assert.ok(tigerEvent);
   assert.ok(eventCard?.classList.contains('itinerary-day-event-card--with-menu'));
   assert.match(allTextFor(tigerEvent), /Location: Eurasia Wilds/);
   assert.match(
      imageSrcFor(tigerEvent),
      /images\/details\/guardians-talks\/eurasia-wilds\/amur-tiger\.png$/
   );
   assert.equal(tigerEvent.querySelector('.itinerary-day-scheduled-pill--with-menu'), null);
   assert.equal(menuItems.length, 1);
   assert.equal(menuItems[Position.FIRST]?.textContent, Strings.itinerary.dayPlanner.remove);

   menuItems[Position.FIRST].click();

   assert.deepEqual(unscheduleCalls, []);
   assert.deepEqual(removeCalls, [{
      itemType: 'guardians_talks',
      key: new GuardiansTalkScheduleItemKey('Amur Tiger', '1:30 PM', '2:00 PM').toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledWildEncounterRendersAsTimelineEventCard_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         wildEncounters: [
            {
               name: 'Kangaroo',
               meeting_spot: 'Wild Encounter – Eurasia Meeting Spot',
               start_time: '3:30 PM',
               end_time: '4:15 PM',
               maximum_duration: 45,
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const kangarooEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      /Kangaroo\s+Wild Encounter/.test(allTextFor(event))
   ));
   const eventCard = kangarooEvent?.querySelector('.itinerary-day-event-card');
   const menuItems = [
      ...(eventCard?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];

   assert.ok(kangarooEvent);
   assert.ok(eventCard?.classList.contains('itinerary-day-event-card--with-menu'));
   assert.match(allTextFor(kangarooEvent), /Meeting Spot:/);
   assert.equal(menuItems.length, 1);
   assert.equal(menuItems[Position.FIRST]?.textContent, Strings.itinerary.dayPlanner.remove);

   menuItems[Position.FIRST].click();

   assert.deepEqual(unscheduleCalls, []);
   assert.deepEqual(removeCalls, [{
      itemType: 'wild_encounters',
      key: new WildEncounterScheduleItemKey('Kangaroo', '3:30 PM', '4:15 PM').toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledAttractionRendersAsTimelineEventCardWith_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         attractions: [
            {
               name: 'Zoomobile',
               subtitle: 'Ride the rails',
               region: 'Front Courtyard',
               price: 'Free with admission',
               start_time: '2:30 PM',
               end_time: '3:00 PM',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const zoomobileEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      allTextFor(event).includes('Zoomobile')
   ));
   const eventCard = zoomobileEvent?.querySelector('.itinerary-day-event-card');
   const menuItems = [
      ...(eventCard?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];

   assert.ok(zoomobileEvent);
   assert.ok(eventCard?.classList.contains('itinerary-day-event-card--with-menu'));
   assert.match(allTextFor(zoomobileEvent), /Location: Front Courtyard/);
   assert.ok(eventCard?.classList.contains('itinerary-day-scheduled-pill--region-front-courtyard'));
   assert.match(allTextFor(zoomobileEvent), /Price: Free with admission/);
   assert.match(
      imageSrcFor(zoomobileEvent),
      /images\/details\/attractions\/zoomobile\.png$/
   );
   assert.equal(zoomobileEvent.querySelector('.itinerary-day-scheduled-pill'), null);
   assert.equal(menuItems.length, 2);
   assert.equal(menuItems[Position.FIRST]?.textContent, Strings.itinerary.dayPlanner.unschedule);
   assert.equal(menuItems[Position.SECOND]?.textContent, Strings.itinerary.dayPlanner.remove);

   menuItems[Position.FIRST].click();

   assert.deepEqual(unscheduleCalls, [{
      itemType: 'attractions',
      key: 'Zoomobile',
   }]);
   assert.deepEqual(removeCalls, []);

   menuItems[Position.SECOND].click();

   assert.deepEqual(removeCalls, [{
      itemType: 'attractions',
      key: 'Zoomobile',
   }]);
});


test('Test_Scheduled_TestScheduledTransportationRendersAsTimelineEventCardWith_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: 'Zoomobile',
               added_as_attraction: true,
               start_time: '2:30 PM',
               end_time: '3:00 PM',
               legs: [
                  {
                     from_station: 'Main Station',
                     to_station: 'Canadian Domain',
                     start_time: '2:30 PM',
                     end_time: '2:40 PM',
                  },
                  {
                     from_station: 'Canadian Domain',
                     to_station: 'Wildlife Health',
                     start_time: '2:40 PM',
                     end_time: '3:00 PM',
                  },
               ],
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const zoomobileEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      allTextFor(event).includes('Zoomobile')
   ));
   const eventCard = zoomobileEvent?.querySelector('.itinerary-day-event-card');
   const menuItems = [
      ...(eventCard?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];
   const text = allTextFor(planner);

   assert.ok(zoomobileEvent);
   assert.ok(eventCard?.classList.contains('itinerary-day-event-card--with-menu'));
   assert.match(allTextFor(zoomobileEvent), /Main Station → Wildlife Health/);
   assert.match(text, /Attractions \(1\)/);
   assert.match(
      imageSrcFor(zoomobileEvent),
      /images\/details\/transportations\/zoomobile\.png$/
   );
   assert.equal(menuItems.length, 2);
   assert.equal(menuItems[Position.FIRST]?.textContent, Strings.itinerary.dayPlanner.unschedule);
   assert.equal(menuItems[Position.SECOND]?.textContent, Strings.itinerary.dayPlanner.remove);

   menuItems[Position.FIRST].click();

   assert.deepEqual(unscheduleCalls, [{
      itemType: 'transportations',
      key: new TransportationScheduleItemKey('Zoomobile', true).toWire(),
   }]);

   menuItems[Position.SECOND].click();

   assert.deepEqual(removeCalls, [{
      itemType: 'transportations',
      key: new TransportationScheduleItemKey('Zoomobile', true).toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledPureTransportationTimelineMenuOmitsUnschedule_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: 'Zoomobile',
               added_as_attraction: false,
               bulk_transit_evaluated: true,
               start_time: '2:30 PM',
               end_time: '3:00 PM',
               legs: [
                  {
                     from_station: 'Main Station',
                     to_station: 'Canadian Domain',
                     start_time: '2:30 PM',
                     end_time: '2:40 PM',
                  },
                  {
                     from_station: 'Canadian Domain',
                     to_station: 'Wildlife Health',
                     start_time: '2:40 PM',
                     end_time: '3:00 PM',
                  },
               ],
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: () => {
               throw new Error('pure transportations should not expose unschedule');
            },
            onRemoveItineraryItem: () => {},
         },
      }
   );
   const zoomobileEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      allTextFor(event).includes('Zoomobile')
   ));
   const menuItems = [
      ...(zoomobileEvent?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];

   assert.ok(zoomobileEvent);
   assert.deepEqual(
      menuItems.map((item) => item.textContent),
      [Strings.itinerary.dayPlanner.remove]
   );
});


test('Test_Pre_TestPreOpenWildEncounterKeepsItsStartSlot_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-07-06',
         openTime: '09:30',
         lastAdmissionTime: '17:00',
         closeTime: '18:00',
      },
      {
         ...EMPTY_ITINERARY,
         arrivalTime: '8:45 AM',
         wildEncounters: [
            {
               name: 'Mornings in Malaysia',
               meeting_spot: 'Wild Encounter - Zoo Front Entrance Gates Meeting Spot',
               start_time: '8:45 AM',
               end_time: '9:45 AM',
               maximum_duration: 60,
            },
         ],
      }
   );
   const timelineText = allTextFor(
      planner.querySelector('.itinerary-day-timeline')
   );
   const malaysiaEvent = [...planner.querySelectorAll('.itinerary-day-event')].find(
      (event) => /Mornings in Malaysia\s+Wild Encounter/.test(allTextFor(event))
   );

   assert.match(timelineText, /8:45 AM/);
   assert.ok(malaysiaEvent);
   assert.match(allTextFor(malaysiaEvent), /8:45 AM/);
   assert.match(allTextFor(malaysiaEvent), /9:45 AM/);
});


test('Test_Scheduled_TestScheduledAnimalPillMenuOffersUnscheduleAndRemove_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '1:15 PM',
               end_time: '1:45 PM',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const lionPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes('African Lion')
   ));
   const menuItems = [
      ...(lionPill?.querySelectorAll('.itinerary-day-open-pill-menu-item') ?? []),
   ];

   assert.equal(menuItems.length, 2);
   assert.deepEqual(
      menuItems.map((button) => button.textContent),
      [Strings.itinerary.dayPlanner.unschedule, Strings.itinerary.dayPlanner.remove]
   );

   menuItems[Position.FIRST].click();
   menuItems[Position.SECOND].click();

   assert.deepEqual(unscheduleCalls, [{
      itemType: 'animals',
      key: 'African Lion||Africa Savanna',
   }]);
   assert.deepEqual(removeCalls, [{
      itemType: 'animals',
      key: 'African Lion||Africa Savanna',
   }]);
});


test('Test_Scheduled_TestScheduledListRowsShowUnscheduleAndRemoveButtons_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: 'Amur Tiger',
               location: 'Eurasia Wilds',
               start_time: '1:30 PM',
               end_time: '2:00 PM',
               maximum_duration: 30,
            },
         ],
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '1:00 PM',
               end_time: '1:30 PM',
            },
         ],
         attractions: [
            {
               name: 'Zoomobile',
               subtitle: 'Ride the rails',
               start_time: '2:30 PM',
               end_time: '3:00 PM',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: (request) => {
               unscheduleCalls.push(request);
            },
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const dayItemsSections = [...planner.querySelectorAll('.itinerary-day-items-sections')];
   const scheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.scheduledTitle)
   ));
   const unscheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.unscheduledTitle)
   ));
   const scheduledButtons = scheduledList?.querySelectorAll('.itin-panel-item-action-btn') ?? [];
   const tigerRow = [...(scheduledList?.querySelectorAll('.itin-panel-item') ?? [])].find((row) => (
      allTextFor(row).includes('Amur Tiger')
   ));
   const tigerButtons = tigerRow?.querySelectorAll('.itin-panel-item-action-btn') ?? [];

   assert.equal(scheduledButtons.length, 5);
   assert.equal(
      scheduledButtons.every((button) => (
         button.textContent === Strings.itinerary.dayPlanner.unschedule || button.textContent === Strings.itinerary.dayPlanner.remove
      )),
      true
   );
   assert.equal(tigerButtons.length, 1);
   assert.equal(tigerButtons[Position.FIRST]?.textContent, Strings.itinerary.dayPlanner.remove);
   assert.equal(unscheduledList.querySelectorAll('.itin-panel-item-action-btn').length, 0);

   [...scheduledButtons]
      .filter((button) => button.textContent === Strings.itinerary.dayPlanner.unschedule)
      .forEach((button) => {
         button.click();
      });

   assert.deepEqual(unscheduleCalls, [
      {
         itemType: 'animals',
         key: 'African Lion||Africa Savanna',
      },
      {
         itemType: 'attractions',
         key: 'Zoomobile',
      },
   ]);
   assert.equal(removeCalls.length, 0);
});


test('Test_Day_TestDayPlannerStacksZooHoursAndArrivalMarkers_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime: '09:30',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      }
   );
   const openTimeCell = [...planner.querySelectorAll('.itinerary-day-time')].find((cell) => (
      cell.querySelector('.itinerary-day-time-label')?.textContent === '9:30 AM'
   ));
   const arrivalStrip = boundaryMarkerStripByLabel(planner, Strings.itinerary.dayPlanner.arrivalLabel);
   const markers = arrivalStrip?.querySelectorAll('.itinerary-day-boundary-marker') ?? [];

   assert.match(allTextFor(openTimeCell), new RegExp(Strings.itinerary.dayPlanner.openLabel));
   assert.ok(arrivalStrip);
   assert.equal(markers.length, 1);
   assert.equal(arrivalStrip?.querySelector('.itinerary-day-boundary-marker')?.attributes?.['aria-label'], Strings.itinerary.dayPlanner.arrivalLabel);
});


test('Test_Day_TestDayPlannerRendersScheduledGuardiansTalksAndWild_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         guardiansTalks: [
            {
               name: 'Amur Tiger',
               location: 'Eurasia Wilds',
               start_time: '1:30 PM',
               end_time: '2:00 PM',
               maximum_duration: 30,
            },
         ],
         wildEncounters: [
            {
               name: 'African Rainforest',
               meeting_spot: 'Wild Encounter - Africa Meeting Spot',
               start_time: '2:00 PM',
               end_time: '2:45 PM',
               maximum_duration: 45,
            },
         ],
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '1:00 PM',
               end_time: '1:30 PM',
            },
            {
               species: 'Giant Panda',
               exhibit: 'Eurasia Wilds',
            },
         ],
         attractions: [
            {
               name: 'Conservation Carousel',
               subtitle: 'Carousels are timeless and fun for all ages!',
            },
            {
               name: 'Zoomobile',
               subtitle: 'Ride the rails',
               start_time: '2:30 PM',
               end_time: '3:00 PM',
            },
         ],
      }
   );
   const text = allTextFor(planner);

   assert.match(text, /Amur Tiger\s+Meet The Guardians Talk/);
   assert.match(text, /Location: Eurasia Wilds/);
   assert.match(text, /African Rainforest\s+Wild Encounter/);
   assert.match(text, /Meeting Spot: Wild Encounter - Africa Meeting Spot/);
   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.scheduledTitle));
   assert.match(text, /Meet The Guardians \(1\)/);
   assert.match(text, /Wild Encounters \(1\)/);
   assert.match(text, /Animals \(1\)/);
   assert.match(text, /African Lion/);
   assert.match(text, /Attractions \(1\)/);
   assert.match(text, /Zoomobile/);
   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.unscheduledTitle));
   assert.match(text, /Animals \(1\)/);
   assert.match(text, /Giant Panda/);
   assert.match(text, /Attractions \(1\)/);
   assert.match(text, /Conservation Carousel/);
   assert.doesNotMatch(text, /Unscheduled Items[\s\S]*Meet The Guardians/);
   assert.doesNotMatch(text, /Unscheduled Items[\s\S]*Wild Encounters/);
   assert.ok(text.indexOf(Strings.itinerary.dayPlanner.scheduledTitle) < text.indexOf(Strings.itinerary.dayPlanner.unscheduledTitle));

   const timelineEventTexts = timelineScheduledPillTexts(planner);

   assert.equal(timelineEventTexts.length, 4);
   assert.ok(timelineEventTexts.some((eventText) => eventText.includes('African Lion')));
   assert.ok(timelineEventTexts.some((eventText) => /Amur Tiger\s+Meet The Guardians Talk/.test(eventText)));
   assert.ok(timelineEventTexts.some((eventText) => /African Rainforest\s+Wild Encounter/.test(eventText)));
   assert.ok(timelineEventTexts.some((eventText) => eventText.includes('Zoomobile')));

   const dayItemsSections = [...planner.querySelectorAll('.itinerary-day-items-sections')];
   const scheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.scheduledTitle)
   ));
   const unscheduledList = dayItemsSections.find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(Strings.itinerary.dayPlanner.unscheduledTitle)
   ));

   assert.equal(
      scheduledList?.querySelectorAll('.itin-panel-section-edit-btn').length,
      2
   );
   assert.ok(
      (unscheduledList?.querySelectorAll('.itin-panel-section-edit-btn').length ?? 0) > 0
   );
});


test('Test_Day_TestDayPlannerPositionsOffSlotScheduledItemsBetween_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '1:15 PM',
               end_time: '1:45 PM',
            },
         ],
      }
   );
   const lionPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes('African Lion')
   ));
   const lionStrip = lionPill?.parentElement;

   assert.ok(lionPill);
   assert.equal(lionStrip?.className, 'itinerary-day-pill-strip');
   assert.equal(lionStrip?.attributes?.['data-offset-fraction'], '0.5');
   assert.equal(lionPill.attributes?.['data-duration-fraction'], '1');
});


test('Test_Day_TestDayPlannerRendersScheduledDurationAsALarger_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         arrivalTime: '11:35',
         departureTime: '17:15',
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'Polar Bear',
               exhibit: 'Tundra Trek',
               start_time: '11:35 AM',
               end_time: '11:45 AM',
            },
         ],
      }
   );
   const polarPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes('Polar Bear')
   ));
   const polarStrip = polarPill?.parentElement;

   assert.ok(polarPill);
   assert.equal(polarStrip?.className, 'itinerary-day-pill-strip');
   assert.equal(polarStrip?.attributes?.['data-scheduled-column'], 'true');
   assert.equal(polarPill.attributes?.['data-duration-fraction'], String(10 / 30));
   assert.equal(
      Boolean(boundaryMarkerByLabel(planner, Strings.itinerary.dayPlanner.arrivalLabel)),
      true
   );
   assert.ok(boundaryMarkerByLabel(planner, 'Departure'));
   assert.equal(
      [...planner.querySelectorAll('.itinerary-day-boundary-marker')].some((marker) => (
         marker.attributes?.['aria-label'] === 'Polar Bear'
      )),
      false
   );
});


test('Test_Day_TestDayPlannerKeepsShortScheduledVisitsReadable_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'Ring-Tailed Lemur',
               exhibit: 'Australasia',
               start_time: '12:00',
               end_time: '12:08',
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: () => {},
         },
      }
   );
   const lemurPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes('Ring-Tailed Lemur')
   ));

   assert.ok(lemurPill?.classList.contains('itinerary-day-scheduled-pill--with-menu'));
   assert.equal(lemurPill.attributes?.['data-duration-fraction'], String(8 / 30));
   assert.match(allTextFor(lemurPill), /Ring-Tailed Lemur/);
});


test('Test_Day_TestDayPlannerMergesOverlappingScheduledPillsIntoCarousel_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'Polar Bear',
               exhibit: 'Tundra Trek',
               start_time: '4:30 PM',
               end_time: '4:32 PM',
            },
            {
               species: 'African Lion',
               exhibit: 'Africa Savanna',
               start_time: '4:32 PM',
               end_time: '4:34 PM',
            },
         ],
      }
   );
   const groupedPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill--grouped')].find((pill) => (
      allTextFor(pill).includes('Polar Bear')
      || allTextFor(pill).includes('African Lion')
   ));

   assert.ok(groupedPill);
   assert.match(allTextFor(groupedPill), /\+ 1/);
});


test('Test_Day_TestDayPlannerKeepsScheduledPillsWithinTheTimeline_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: '2026-06-20',
         openTime: '09:30',
         lastAdmissionTime: '18:00',
         closeTime: '19:00',
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'Solomon Island Leaf Frog',
               exhibit: 'Americas',
               start_time: '11:00 AM',
               end_time: '11:30 AM',
            },
         ],
      }
   );
   const pill = planner.querySelector('.itinerary-day-scheduled-pill');
   const strip = pill?.parentElement;

   assert.ok(pill);
   assert.equal(strip?.attributes?.['data-scheduled-column'], 'true');
   assert.equal(strip?.attributes?.['data-dynamic-horizontal-offset'], undefined);
});


test('Test_MakeDayPlannerPreview_TestGuardiansTalksOmittedFromUnscheduled_ExpectScheduledOnly', () => {
   const talkName = 'Amur Tiger';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: talkName,
               location: 'Eurasia Wilds',
               start_time: '1:30 PM',
               end_time: '2:00 PM',
               maximum_duration: 30,
            },
         ],
      }
   );
   const text = allTextFor(planner);

   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.scheduledTitle));
   assert.match(text, new RegExp(`${Strings.site.nav.meetTheGuardians} \\(1\\)`));
   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.unscheduledTitle));
   assert.match(text, new RegExp(`${Strings.site.nav.animals} \\(0\\)`));
   assert.match(text, new RegExp(`${Strings.map.filter.attractions} \\(0\\)`));
   assert.match(text, new RegExp(`${Strings.entityLabels.transportation} \\(0\\)`));
   assert.doesNotMatch(
      text,
      new RegExp(`${Strings.itinerary.dayPlanner.unscheduledTitle}[\\s\\S]*${Strings.site.nav.meetTheGuardians}`)
   );
   assert.doesNotMatch(
      text,
      new RegExp(`${Strings.itinerary.dayPlanner.unscheduledTitle}[\\s\\S]*${Strings.site.nav.wildEncounters}`)
   );
});


test('Test_MakeDayPlannerPreview_TestUnscheduledTransportation_ExpectRemoveOnly', () => {
   const scheduleCalls = [];
   const removeCalls = [];
   const addedAsAttraction = false;
   const transportationKey = new TransportationScheduleItemKey(transportationName, addedAsAttraction).toWire();

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: transportationName,
               added_as_attraction: addedAsAttraction,
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onScheduleItineraryItem: (pick) => {
               scheduleCalls.push(pick);
            },
            onUnscheduleItineraryItem: () => {},
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const text = allTextFor(planner);
   const unscheduledList = [...planner.querySelectorAll('.itinerary-day-items-sections')].find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(
         Strings.itinerary.dayPlanner.unscheduledTitle
      )
   ));
   const zoomobileRow = [...(unscheduledList?.querySelectorAll('.itin-panel-item') ?? [])].find((row) => (
      allTextFor(row).includes(transportationName)
   ));
   const zoomobileButtons = [...(zoomobileRow?.querySelectorAll('.itin-panel-item-action-btn') ?? [])];

   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.unscheduledTitle));
   assert.match(text, new RegExp(`${Strings.entityLabels.transportation} \\(1\\)`));
   assert.deepEqual(
      zoomobileButtons.map((button) => button.textContent),
      [Strings.itinerary.dayPlanner.remove]
   );

   zoomobileButtons.at(Position.FIRST)?.click();

   assert.equal(scheduleCalls.length, 0);
   assert.deepEqual(removeCalls, [{
      itemType: ScheduleItemKind.TRANSPORTATION.itemType,
      key: transportationKey,
   }]);
});


test('Test_MakeDayPlannerPreview_TestBulkEvaluatedTransitWithoutLegs_ExpectScheduledRemove', () => {
   const removeCalls = [];
   const addedAsAttraction = false;
   const transportationKey = new TransportationScheduleItemKey(transportationName, addedAsAttraction).toWire();

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: transportationName,
               added_as_attraction: addedAsAttraction,
               bulk_transit_evaluated: true,
               legs: [],
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: () => {},
            onRemoveItineraryItem: (request) => {
               removeCalls.push(request);
            },
         },
      }
   );
   const text = allTextFor(planner);
   const scheduledList = [...planner.querySelectorAll('.itinerary-day-items-sections')].find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(
         Strings.itinerary.dayPlanner.scheduledTitle
      )
   ));
   const zoomobileRow = [...(scheduledList?.querySelectorAll('.itin-panel-item') ?? [])].find((row) => (
      allTextFor(row).includes(transportationName)
   ));
   const zoomobileButtons = [...(zoomobileRow?.querySelectorAll('.itin-panel-item-action-btn') ?? [])];
   const zoomobileMeta = allTextFor(
      zoomobileRow?.querySelector('.itin-panel-meta') ?? createNode('div')
   );

   assert.match(text, new RegExp(Strings.itinerary.dayPlanner.scheduledTitle));
   assert.match(text, new RegExp(`${Strings.entityLabels.transportation} \\(1\\)`));
   assert.doesNotMatch(
      text,
      new RegExp(`${Strings.itinerary.dayPlanner.unscheduledTitle}[\\s\\S]*${Strings.entityLabels.transportation} \\(1\\)`)
   );
   assert.doesNotMatch(
      text,
      new RegExp(`${Strings.itinerary.dayPlanner.unscheduledTitle}[\\s\\S]*${transportationName}`)
   );
   assert.equal(zoomobileMeta, '');
   assert.deepEqual(
      zoomobileButtons.map((button) => button.textContent),
      [Strings.itinerary.dayPlanner.remove]
   );

   zoomobileButtons.at(Position.FIRST)?.click();

   assert.deepEqual(removeCalls, [{
      itemType: ScheduleItemKind.TRANSPORTATION.itemType,
      key: transportationKey,
   }]);
});


test('Test_MakeDayPlannerPreview_TestBulkEvaluatedTransitWithLegs_ExpectStationsAndTime', () => {
   const addedAsAttraction = false;
   const firstStation = 'Main Station';
   const lastStation = 'Wildlife Health';
   const startTime = '2:30 PM';
   const endTime = '3:00 PM';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: transportationName,
               added_as_attraction: addedAsAttraction,
               bulk_transit_evaluated: true,
               start_time: startTime,
               end_time: endTime,
               legs: [
                  {
                     from_station: firstStation,
                     to_station: 'Canadian Domain',
                     start_time: startTime,
                     end_time: '2:40 PM',
                  },
                  {
                     from_station: 'Canadian Domain',
                     to_station: lastStation,
                     start_time: '2:40 PM',
                     end_time: endTime,
                  },
               ],
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: () => {
               throw new Error('pure transportations should not expose unschedule');
            },
            onRemoveItineraryItem: () => {},
         },
      }
   );
   const text = allTextFor(planner);
   const scheduledList = [...planner.querySelectorAll('.itinerary-day-items-sections')].find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(
         Strings.itinerary.dayPlanner.scheduledTitle
      )
   ));
   const zoomobileRow = [...(scheduledList?.querySelectorAll('.itin-panel-item') ?? [])].find((row) => (
      allTextFor(row).includes(transportationName)
   ));
   const rowText = allTextFor(zoomobileRow);
   const buttons = [...(zoomobileRow?.querySelectorAll('.itin-panel-item-action-btn') ?? [])]
      .map((button) => button.textContent);

   assert.match(text, new RegExp(`${Strings.itinerary.dayPlanner.scheduledTitle}[\\s\\S]*${Strings.entityLabels.transportation} \\(1\\)`));
   assert.match(rowText, new RegExp(Strings.labels.transportationStations(firstStation, lastStation)));
   assert.match(rowText, new RegExp(`Time: ~${startTime}`));
   assert.deepEqual(buttons, [Strings.itinerary.dayPlanner.remove]);
   assert.doesNotMatch(
      text,
      new RegExp(`${Strings.itinerary.dayPlanner.unscheduledTitle}[\\s\\S]*${transportationName}`)
   );
});


test('Test_MakeDayPlannerPreview_TestScheduledTransportationSequences_ExpectSplitRows', () => {
   const firstSequenceStart = '9:00 AM';
   const firstFrom = 'Main Zoomobile Station';
   const firstTo = 'Africa Zoomobile Station';
   const secondFrom = 'Canadian Domain Zoomobile Station';
   const secondTo = 'Main Zoomobile Station';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: transportationName,
               added_as_attraction: false,
               bulk_transit_evaluated: true,
               start_time: firstSequenceStart,
               end_time: '11:19 AM',
               legs: [
                  {
                     from_station: firstFrom,
                     to_station: 'Canadian Domain Zoomobile Station',
                     start_time: firstSequenceStart,
                     end_time: '9:20 AM',
                  },
                  {
                     from_station: 'Canadian Domain Zoomobile Station',
                     to_station: firstTo,
                     start_time: '9:20 AM',
                     end_time: '9:30 AM',
                  },
                  {
                     from_station: secondFrom,
                     to_station: 'Africa Zoomobile Station',
                     start_time: '10:24 AM',
                     end_time: '10:34 AM',
                  },
                  {
                     from_station: 'Africa Zoomobile Station',
                     to_station: 'Tundra Zoomobile Station',
                     start_time: '10:34 AM',
                     end_time: '10:49 AM',
                  },
                  {
                     from_station: 'Tundra Zoomobile Station',
                     to_station: 'Eurasia Zoomobile Station',
                     start_time: '10:49 AM',
                     end_time: '11:04 AM',
                  },
                  {
                     from_station: 'Eurasia Zoomobile Station',
                     to_station: secondTo,
                     start_time: '11:04 AM',
                     end_time: '11:19 AM',
                  },
               ],
            },
         ],
      }
   );
   const scheduledList = [...planner.querySelectorAll('.itinerary-day-items-sections')].find((section) => (
      section.querySelector('.itinerary-day-items-title')?.textContent?.includes(
         Strings.itinerary.dayPlanner.scheduledTitle
      )
   ));
   const zoomobileRows = [...(scheduledList?.querySelectorAll('.itin-panel-item') ?? [])].filter((row) => (
      allTextFor(row).includes(transportationName)
   ));
   const firstRowText = allTextFor(zoomobileRows.at(Position.FIRST));
   const secondRowText = allTextFor(zoomobileRows.at(Position.SECOND));

   assert.match(allTextFor(scheduledList), new RegExp(`${Strings.entityLabels.transportation} \\(2\\)`));
   assert.equal(zoomobileRows.length, Position.THIRD);
   assert.match(firstRowText, new RegExp(Strings.labels.transportationStations(firstFrom, firstTo)));
   assert.match(secondRowText, new RegExp(Strings.labels.transportationStations(secondFrom, secondTo)));
   assert.match(firstRowText, new RegExp(`Time: ~${firstSequenceStart}`));
   assert.match(secondRowText, /Time: ~10:25 AM/);
});
