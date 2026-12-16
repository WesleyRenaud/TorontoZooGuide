import assert from 'node:assert/strict';
import test, { mock } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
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
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_LION_AFRICA_SAVANNA = 'African Lion||Africa Savanna';
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN;
const CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION;
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const DATE_2026_06_20 = VisitDateValidator.isoDateString(2026, 6, 20);
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const EURASIA_ZOOMOBILE_STATION = TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION;
const MAIN_STATION = 'Main Station';
const MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION;
const POLAR_BEAR = 'Polar Bear';
const PURE_TRANSPORTATIONS_SHOULD_NOT_EXPOSE_UNSCHEDULE = 'pure transportations should not expose unschedule';
const RIDE_THE_RAILS = 'Ride the rails';
const RING_TAILED_LEMUR = 'Ring-Tailed Lemur';
const TIME_09_30 = ZooClockTimeHelper.timeKeyString(9, 30);
const TIME_09_45 = ZooClockTimeHelper.timeKeyString(9, 45);
const TIME_10_34_AM = ZooClockTimeHelper.displayString(10, 34);
const TIME_10_49_AM = ZooClockTimeHelper.displayString(10, 49);
const TIME_11_04_AM = ZooClockTimeHelper.displayString(11, 4);
const TIME_11_19_AM = ZooClockTimeHelper.displayString(11, 19);
const TIME_17_00 = ZooClockTimeHelper.timeKeyString(17, 0);
const TIME_17_15 = ZooClockTimeHelper.timeKeyString(17, 15);
const TIME_18_00 = ZooClockTimeHelper.timeKeyString(18, 0);
const TIME_18_30 = ZooClockTimeHelper.timeKeyString(18, 30);
const TIME_19_00 = ZooClockTimeHelper.timeKeyString(19, 0);
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);
const TIME_1_15_PM = ZooClockTimeHelper.displayString(13, 15);
const TIME_1_30_PM = ZooClockTimeHelper.displayString(13, 30);
const TIME_1_45_PM = ZooClockTimeHelper.displayString(13, 45);
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);
const TIME_2_30_PM = ZooClockTimeHelper.displayString(14, 30);
const TIME_2_40_PM = ZooClockTimeHelper.displayString(14, 40);
const TIME_3_00_PM = ZooClockTimeHelper.displayString(15, 0);
const TIME_3_30_PM = ZooClockTimeHelper.displayString(15, 30);
const TIME_4_15_PM = ZooClockTimeHelper.displayString(16, 15);
const TIME_4_32_PM = ZooClockTimeHelper.displayString(16, 32);
const TIME_8_45_AM = ZooClockTimeHelper.displayString(8, 45);
const TIME_9_20_AM = ZooClockTimeHelper.displayString(9, 20);
const TIME_9_30_AM = ZooClockTimeHelper.displayString(9, 30);
const TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK;
const TUNDRA_ZOOMOBILE_STATION = TestPlaces.transportation.TUNDRA_ZOOMOBILE_STATION;
const WILDLIFE_HEALTH = 'Wildlife Health';

installPanelRowsTestHooks();


const transportationName = TestPlaces.transportation.ZOOMMOBILE;


const zooHours = {
   date: DATE_2026_06_20,
   openTime: TIME_09_30,
   lastAdmissionTime: TIME_18_00,
   closeTime: TIME_19_00,
};


test('Test_MakeDayPlannerPreview_TestArgs_ExpectDelegatesToView', () => {
   const original = DayPlannerView.makeDayPlannerPreview;
   const hours = 'hours';
   const itinerary = { date: DATE_2026_06_15 };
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
   const earlyAdmissionTime = ZooClockTimeHelper.timeKeyString(9, 0);
   const openTime = TIME_09_30;
   const zooHours = {
      date: DATE_2026_06_20,
      earlyAdmissionTime,
      openTime,
      lastAdmissionTime: TIME_18_00,
      closeTime: TIME_19_00,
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         arrivalTime: TIME_09_45,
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         arrivalTime: TIME_09_45,
         departureTime: TIME_17_15,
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         departureTime: TIME_18_30,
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
   const invalidDeparture = ZooClockTimeHelper.displayString(20, 0);
   const restoredDeparture = ZooClockTimeHelper.formatClockTime(TIME_18_30);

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
         date: DATE_2026_06_15,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_17_00,
         closeTime: TIME_18_00,
      },
      {
         departureTime: TIME_17_15,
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
   const arrivalTime = TIME_09_30;

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: arrivalTime,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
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
               end_time: TIME_09_45,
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
         date: DATE_2026_06_15,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_17_00,
         closeTime: TIME_18_00,
      },
      {
         departureTime: TIME_18_00,
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      }
   );
   const closeTime = ZooClockTimeHelper.formatClockTime(TIME_18_00);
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
   const arrivalTime = TIME_09_45;
   const departureTime = TIME_17_15;
   const offsetFraction = '0.5';

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         events: [
            {
               event_type: 'lunch',
               start_time: ZooClockTimeHelper.displayString(12, 0),
               end_time: ZooClockTimeHelper.displayString(12, 40),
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: AMUR_TIGER,
               location: EURASIA_WILDS,
               start_time: TIME_1_30_PM,
               end_time: TIME_2_00_PM,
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
      allTextFor(event).includes(AMUR_TIGER)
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
      key: new GuardiansTalkScheduleItemKey(AMUR_TIGER, TIME_1_30_PM, TIME_2_00_PM).toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledWildEncounterRendersAsTimelineEventCard_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         wildEncounters: [
            {
               name: 'Kangaroo',
               meeting_spot: 'Wild Encounter – Eurasia Meeting Spot',
               start_time: TIME_3_30_PM,
               end_time: TIME_4_15_PM,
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
      key: new WildEncounterScheduleItemKey('Kangaroo', TIME_3_30_PM, TIME_4_15_PM).toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledAttractionRendersAsTimelineEventCardWith_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         attractions: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               subtitle: RIDE_THE_RAILS,
               region: 'Front Courtyard',
               price: 'Free with admission',
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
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
      allTextFor(event).includes(TestPlaces.transportation.ZOOMMOBILE)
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
      key: TestPlaces.transportation.ZOOMMOBILE,
   }]);
   assert.deepEqual(removeCalls, []);

   menuItems[Position.SECOND].click();

   assert.deepEqual(removeCalls, [{
      itemType: 'attractions',
      key: TestPlaces.transportation.ZOOMMOBILE,
   }]);
});


test('Test_Scheduled_TestScheduledTransportationRendersAsTimelineEventCardWith_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               added_as_attraction: true,
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
               legs: [
                  {
                     from_station: MAIN_STATION,
                     to_station: CANADIAN_DOMAIN,
                     start_time: TIME_2_30_PM,
                     end_time: TIME_2_40_PM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN,
                     to_station: WILDLIFE_HEALTH,
                     start_time: TIME_2_40_PM,
                     end_time: TIME_3_00_PM,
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
      allTextFor(event).includes(TestPlaces.transportation.ZOOMMOBILE)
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
      key: new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, true).toWire(),
   }]);

   menuItems[Position.SECOND].click();

   assert.deepEqual(removeCalls, [{
      itemType: 'transportations',
      key: new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, true).toWire(),
   }]);
});


test('Test_Scheduled_TestScheduledPureTransportationTimelineMenuOmitsUnschedule_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         transportations: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               added_as_attraction: false,
               bulk_transit_evaluated: true,
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
               legs: [
                  {
                     from_station: MAIN_STATION,
                     to_station: CANADIAN_DOMAIN,
                     start_time: TIME_2_30_PM,
                     end_time: TIME_2_40_PM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN,
                     to_station: WILDLIFE_HEALTH,
                     start_time: TIME_2_40_PM,
                     end_time: TIME_3_00_PM,
                  },
               ],
            },
         ],
      },
      {},
      {
         scheduleHandlers: {
            onUnscheduleItineraryItem: () => {
               throw new Error(PURE_TRANSPORTATIONS_SHOULD_NOT_EXPOSE_UNSCHEDULE);
            },
            onRemoveItineraryItem: () => {},
         },
      }
   );
   const zoomobileEvent = [...planner.querySelectorAll('.itinerary-day-event')].find((event) => (
      allTextFor(event).includes(TestPlaces.transportation.ZOOMMOBILE)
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
         date: VisitDateValidator.isoDateString(2026, 7, 6),
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_17_00,
         closeTime: TIME_18_00,
      },
      {
         ...EMPTY_ITINERARY,
         arrivalTime: TIME_8_45_AM,
         wildEncounters: [
            {
               name: 'Mornings in Malaysia',
               meeting_spot: 'Wild Encounter - Zoo Front Entrance Gates Meeting Spot',
               start_time: TIME_8_45_AM,
               end_time: ZooClockTimeHelper.displayString(9, 45),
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

   assert.match(timelineText, new RegExp(TIME_8_45_AM));
   assert.ok(malaysiaEvent);
   assert.match(allTextFor(malaysiaEvent), new RegExp(TIME_8_45_AM));
   assert.match(allTextFor(malaysiaEvent), new RegExp(ZooClockTimeHelper.displayString(9, 45)));
});


test('Test_Scheduled_TestScheduledAnimalPillMenuOffersUnscheduleAndRemove_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_1_15_PM,
               end_time: TIME_1_45_PM,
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
      allTextFor(pill).includes(AFRICAN_LION)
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
      key: AFRICAN_LION_AFRICA_SAVANNA,
   }]);
   assert.deepEqual(removeCalls, [{
      itemType: 'animals',
      key: AFRICAN_LION_AFRICA_SAVANNA,
   }]);
});


test('Test_Scheduled_TestScheduledListRowsShowUnscheduleAndRemoveButtons_ExpectOk', () => {
   const unscheduleCalls = [];
   const removeCalls = [];
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: AMUR_TIGER,
               location: EURASIA_WILDS,
               start_time: TIME_1_30_PM,
               end_time: TIME_2_00_PM,
               maximum_duration: 30,
            },
         ],
         animals: [
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_1_00_PM,
               end_time: TIME_1_30_PM,
            },
         ],
         attractions: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               subtitle: RIDE_THE_RAILS,
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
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
      allTextFor(row).includes(AMUR_TIGER)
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
         key: AFRICAN_LION_AFRICA_SAVANNA,
      },
      {
         itemType: 'attractions',
         key: TestPlaces.transportation.ZOOMMOBILE,
      },
   ]);
   assert.equal(removeCalls.length, 0);
});


test('Test_Day_TestDayPlannerStacksZooHoursAndArrivalMarkers_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         arrivalTime: TIME_09_30,
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
      }
   );
   const openTimeCell = [...planner.querySelectorAll('.itinerary-day-time')].find((cell) => (
      cell.querySelector('.itinerary-day-time-label')?.textContent === TIME_9_30_AM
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         guardiansTalks: [
            {
               name: AMUR_TIGER,
               location: EURASIA_WILDS,
               start_time: TIME_1_30_PM,
               end_time: TIME_2_00_PM,
               maximum_duration: 30,
            },
         ],
         wildEncounters: [
            {
               name: TestPlaces.exhibits.AFRICAN_RAINFOREST,
               meeting_spot: TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
               start_time: TIME_2_00_PM,
               end_time: ZooClockTimeHelper.displayString(14, 45),
               maximum_duration: 45,
            },
         ],
         animals: [
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_1_00_PM,
               end_time: TIME_1_30_PM,
            },
            {
               species: 'Giant Panda',
               exhibit: EURASIA_WILDS,
            },
         ],
         attractions: [
            {
               name: TestPlaces.attractions.CONSERVATION_CAROUSEL,
               subtitle: 'Carousels are timeless and fun for all ages!',
            },
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               subtitle: RIDE_THE_RAILS,
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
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
   assert.ok(timelineEventTexts.some((eventText) => eventText.includes(AFRICAN_LION)));
   assert.ok(timelineEventTexts.some((eventText) => /Amur Tiger\s+Meet The Guardians Talk/.test(eventText)));
   assert.ok(timelineEventTexts.some((eventText) => /African Rainforest\s+Wild Encounter/.test(eventText)));
   assert.ok(timelineEventTexts.some((eventText) => eventText.includes(TestPlaces.transportation.ZOOMMOBILE)));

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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_1_15_PM,
               end_time: TIME_1_45_PM,
            },
         ],
      }
   );
   const lionPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes(AFRICAN_LION)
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
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         arrivalTime: ZooClockTimeHelper.timeKeyString(11, 35),
         departureTime: TIME_17_15,
         itineraryConfig: TEST_ITINERARY_CONFIG,
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: POLAR_BEAR,
               exhibit: TUNDRA_TREK,
               start_time: ZooClockTimeHelper.displayString(11, 35),
               end_time: ZooClockTimeHelper.displayString(11, 45),
            },
         ],
      }
   );
   const polarPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill')].find((pill) => (
      allTextFor(pill).includes(POLAR_BEAR)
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
         marker.attributes?.['aria-label'] === POLAR_BEAR
      )),
      false
   );
});


test('Test_Day_TestDayPlannerKeepsShortScheduledVisitsReadable_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: RING_TAILED_LEMUR,
               exhibit: 'Australasia',
               start_time: ZooClockTimeHelper.timeKeyString(12, 0),
               end_time: ZooClockTimeHelper.timeKeyString(12, 8),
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
      allTextFor(pill).includes(RING_TAILED_LEMUR)
   ));

   assert.ok(lemurPill?.classList.contains('itinerary-day-scheduled-pill--with-menu'));
   assert.equal(lemurPill.attributes?.['data-duration-fraction'], String(8 / 30));
   assert.match(allTextFor(lemurPill), /Ring-Tailed Lemur/);
});


test('Test_Day_TestDayPlannerMergesOverlappingScheduledPillsIntoCarousel_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: POLAR_BEAR,
               exhibit: TUNDRA_TREK,
               start_time: ZooClockTimeHelper.displayString(16, 30),
               end_time: TIME_4_32_PM,
            },
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               start_time: TIME_4_32_PM,
               end_time: ZooClockTimeHelper.displayString(16, 34),
            },
         ],
      }
   );
   const groupedPill = [...planner.querySelectorAll('.itinerary-day-scheduled-pill--grouped')].find((pill) => (
      allTextFor(pill).includes(POLAR_BEAR)
      || allTextFor(pill).includes(AFRICAN_LION)
   ));

   assert.ok(groupedPill);
   assert.match(allTextFor(groupedPill), /\+ 1/);
});


test('Test_Day_TestDayPlannerKeepsScheduledPillsWithinTheTimeline_ExpectOk', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: TIME_09_30,
         lastAdmissionTime: TIME_18_00,
         closeTime: TIME_19_00,
      },
      {
         ...EMPTY_ITINERARY,
         animals: [
            {
               species: 'Solomon Island Leaf Frog',
               exhibit: 'Americas',
               start_time: ZooClockTimeHelper.displayString(11, 0),
               end_time: ZooClockTimeHelper.displayString(11, 30),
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
   const talkName = AMUR_TIGER;

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      zooHours,
      {
         ...EMPTY_ITINERARY,
         guardiansTalks: [
            {
               name: talkName,
               location: EURASIA_WILDS,
               start_time: TIME_1_30_PM,
               end_time: TIME_2_00_PM,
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
   const firstStation = MAIN_STATION;
   const lastStation = WILDLIFE_HEALTH;
   const startTime = TIME_2_30_PM;
   const endTime = TIME_3_00_PM;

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
                     to_station: CANADIAN_DOMAIN,
                     start_time: startTime,
                     end_time: TIME_2_40_PM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN,
                     to_station: lastStation,
                     start_time: TIME_2_40_PM,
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
               throw new Error(PURE_TRANSPORTATIONS_SHOULD_NOT_EXPOSE_UNSCHEDULE);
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
   const firstSequenceStart = ZooClockTimeHelper.displayString(9, 0);
   const firstFrom = MAIN_ZOOMOBILE_STATION;
   const firstTo = AFRICA_ZOOMOBILE_STATION;
   const secondFrom = CANADIAN_DOMAIN_ZOOMOBILE_STATION;
   const secondTo = MAIN_ZOOMOBILE_STATION;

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
               end_time: TIME_11_19_AM,
               legs: [
                  {
                     from_station: firstFrom,
                     to_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
                     start_time: firstSequenceStart,
                     end_time: TIME_9_20_AM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
                     to_station: firstTo,
                     start_time: TIME_9_20_AM,
                     end_time: TIME_9_30_AM,
                  },
                  {
                     from_station: secondFrom,
                     to_station: AFRICA_ZOOMOBILE_STATION,
                     start_time: ZooClockTimeHelper.displayString(10, 24),
                     end_time: TIME_10_34_AM,
                  },
                  {
                     from_station: AFRICA_ZOOMOBILE_STATION,
                     to_station: TUNDRA_ZOOMOBILE_STATION,
                     start_time: TIME_10_34_AM,
                     end_time: TIME_10_49_AM,
                  },
                  {
                     from_station: TUNDRA_ZOOMOBILE_STATION,
                     to_station: EURASIA_ZOOMOBILE_STATION,
                     start_time: TIME_10_49_AM,
                     end_time: TIME_11_04_AM,
                  },
                  {
                     from_station: EURASIA_ZOOMOBILE_STATION,
                     to_station: secondTo,
                     start_time: TIME_11_04_AM,
                     end_time: TIME_11_19_AM,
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
   assert.match(secondRowText, new RegExp(`Time: ~${ZooClockTimeHelper.displayString(10, 25)}`));
});
