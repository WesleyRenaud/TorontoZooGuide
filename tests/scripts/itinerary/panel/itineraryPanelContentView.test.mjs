import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelContentView } from '../../../../scripts/itinerary/panel/itineraryPanelContentView.js';
import { Strings } from '../../../../scripts/strings.js';
import { ItineraryErrorTypes } from '../../../../scripts/itinerary/itineraryErrorTypes.js';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { MOCK_ERROR_TYPES } from '../../helpers/scheduleItemActionsTestSetup.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const BULK_SCHEDULE_FAILED = 'Bulk schedule failed';
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const FAILED_TO_FETCH = 'Failed to fetch';
const TIME_09_30 = ZooClockTimeHelper.timeKeyString(9, 30);
const TIME_10_00 = ZooClockTimeHelper.timeKeyString(10, 0);
const TIME_10_30 = ZooClockTimeHelper.timeKeyString(10, 30);
const TIME_17_00 = ZooClockTimeHelper.timeKeyString(17, 0);
const ZOO_HOURS = {
   open: ZooClockTimeHelper.timeKeyString(9, 0),
   close: ZooClockTimeHelper.timeKeyString(19, 0),
};

const ITINERARY_CONFIG = {
   eventTypes: ['lunch', 'break'],
   visitBoundaryEventTypes: {
      arrival: 'arrival',
      departure: 'departure',
   },
};

function _makeViewShell() {
   const root = createDomNode('div', 'itin-panel-root');
   const sharedHeader = createDomNode('div', 'itin-panel-shared-header');
   const listView = createDomNode('div', 'itin-panel-list-view');
   const dayPlannerView = createDomNode('div', 'itin-panel-day-planner-view');

   root.appendChild(sharedHeader);
   root.appendChild(listView);
   root.appendChild(dayPlannerView);

   return {
      root,
      sharedHeader,
      listView,
      dayPlannerView,
   };
}

function _captureDayPlannerOptions(deps = {}) {
   let plannerOptions = null;
   let timeHandlers = null;

   return {
      deps: {
         _makeViewShell,
         renderEmptyState: () => {},
         makeActions: () => createDomNode('div', 'itin-panel-actions-wrap'),
         createDateCard: () => null,
         buildSections: () => [],
         createSection: () => createDomNode('section', 'itin-panel-section'),
         buildScheduleHandlers: () => ({
            onRemoveItineraryItem: () => {},
         }),
         makeDayPlanner: (_zooHours, _itinerary, handlers, options) => {
            timeHandlers = handlers;
            plannerOptions = options;
            return createDomNode('div', 'day-planner-stub');
         },
         ...deps,
      },
      getPlannerOptions: () => plannerOptions,
      getTimeHandlers: () => timeHandlers,
   };
}

installDomTestHooks();

test('Test_ItineraryPanelContent_TestItineraryPanelContentDestroyRenderedPanelChildrenRunsChildCleanupHooks_ExpectOk', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const child = createDomNode('div', 'panel-child');
   let cleaned = false;

   child.__tzgCleanup = () => {
      cleaned = true;
   };
   bodyEl.appendChild(child);

   ItineraryPanelContentView.destroyRenderedPanelChildren(bodyEl);

   assert.equal(cleaned, true);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentClearRenderedPanelRemovesRenderedChildren_ExpectOk', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   bodyEl.appendChild(createDomNode('div', 'panel-child'));

   ItineraryPanelContentView.clearRenderedPanel(bodyEl);

   assert.equal(bodyEl.children.length, 0);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentOpensTheScheduleModuleFromThe_ExpectOk', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const opened = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      openModule: (options) => {
         opened.push(options);
      },
      buildEventTypes: () => ['lunch'],
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {},
      deps,
   });

   getPlannerOptions()?.onScheduleItemClick?.();

   assert.equal(opened.length, 1);
   assert.deepEqual(opened[0].eventTypes, ['lunch']);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentShowsErrorFeedbackWhenBulkScheduling_ExpectOk', async () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => {
         throw new Error(BULK_SCHEDULE_FAILED);
      },
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {
         refreshed = true;
      },
      deps,
   });

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: BULK_SCHEDULE_FAILED,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentShowsErrorFeedbackWhenNothingIs_ExpectOk', async () => {
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });

   const bodyEl = createDomNode('div', 'side-panel-body');
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => ({
         errorType: MOCK_ERROR_TYPES.BULK_SCHEDULE_ITINERARY_ALREADY_SCHEDULED,
         message: Strings.itinerary.errors.bulkScheduleItineraryAlreadyScheduled,
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {
         refreshed = true;
      },
      deps,
   });

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.errors.bulkScheduleItineraryAlreadyScheduled,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentShowsErrorFeedbackWhenNothingIs_ExpectOk', async () => {
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });

   const bodyEl = createDomNode('div', 'side-panel-body');
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      unscheduleAll: async () => ({
         errorType: MOCK_ERROR_TYPES.UNSCHEDULE_ALL_NOTHING_SCHEDULED,
         message: Strings.itinerary.errors.unscheduleAllNothingScheduled,
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {
         refreshed = true;
      },
      deps,
   });

   await getPlannerOptions()?.onUnscheduleAllItemsClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.errors.unscheduleAllNothingScheduled,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentRefreshesAndShowsNotEnoughTime_ExpectOk', async () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => ({
         issues: [{
            type: 'bulkScheduleItineraryNotEnoughTime',
            items: [],
         }],
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {
         refreshed = true;
      },
      deps,
   });

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.confirmation.bulkScheduleItineraryNotEnoughTimeMessage,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentUsesTheGenericErrorWhenBulk_ExpectOk', async () => {
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => {
         throw new Error('');
      },
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.errors.generic,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentQueuesSuccessFeedbackAfterRebuildSchedule_ExpectOk', async () => {
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => ({
         issues: [],
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [{
            species: 'Tiger',
            exhibit: 'Savanna',
            start_time: TIME_10_00,
            end_time: TIME_10_30,
         }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'success',
      message: Strings.itinerary.dayPlanner.rebuildScheduleSuccess,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildEmptyItineraryPanelContentQueuesSuccessFeedbackAfterRebuildSchedule_ExpectOk', async () => {
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });

   const bodyEl = createDomNode('div', 'side-panel-body');
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => ({
         issues: [],
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildEmptyItineraryPanelContent(bodyEl, ZOO_HOURS, {
      onPanelRefresh: async () => {
         refreshed = true;
      },
      deps,
   });

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'success',
      message: Strings.itinerary.dayPlanner.rebuildScheduleSuccess,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentShowsErrorFeedbackWhenNothingIs_ExpectOk', async () => {
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });

   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      bulkSchedule: async () => ({
         errorType: MOCK_ERROR_TYPES.BULK_SCHEDULE_ITINERARY_ALREADY_SCHEDULED,
         message: Strings.itinerary.errors.bulkScheduleItineraryAlreadyScheduled,
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onRebuildScheduleClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.errors.bulkScheduleItineraryAlreadyScheduled,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentRefreshesAfterArrivalAndDepartureTime_ExpectOk', async () => {
   const arrivalCalls = [];
   const departureCalls = [];
   let refreshed = 0;
   const { deps, getTimeHandlers } = _captureDayPlannerOptions({
      setArrivalTime: async (time) => {
         arrivalCalls.push(time);
      },
      setDepartureTime: async (time) => {
         departureCalls.push(time);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [{ species: 'Tiger', exhibit: 'Savanna' }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed += 1;
         },
         deps,
      }
   );

   await getTimeHandlers()?.onArrivalTimeChange?.(TIME_09_30);
   await getTimeHandlers()?.onDepartureTimeChange?.(TIME_17_00);

   assert.deepEqual(arrivalCalls, [TIME_09_30]);
   assert.deepEqual(departureCalls, [TIME_17_00]);
   assert.equal(refreshed, 2);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentUnschedulesAllItemsAndQueuesSuccess_ExpectOk', async () => {
   let unscheduled = false;
   let refreshed = false;
   const feedbackCalls = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      unscheduleAll: async () => {
         unscheduled = true;
         return {};
      },
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [{
            species: 'Tiger',
            exhibit: 'Savanna',
            start_time: TIME_10_00,
            end_time: TIME_10_30,
         }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onUnscheduleAllItemsClick?.();

   assert.equal(unscheduled, true);
   assert.equal(refreshed, true);
   assert.deepEqual(feedbackCalls, [{
      variant: 'success',
      message: Strings.itinerary.dayPlanner.unscheduleAllSuccess,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentShowsErrorFeedbackWhenNothingIs_ExpectOk', async () => {
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });

   let refreshed = false;
   const feedbackCalls = [];
   const notices = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      unscheduleAll: async () => ({
         errorType: MOCK_ERROR_TYPES.UNSCHEDULE_ALL_NOTHING_SCHEDULED,
         message: Strings.itinerary.errors.unscheduleAllNothingScheduled,
      }),
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
      showNotice: (message) => {
         notices.push(message);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [{
            species: 'Tiger',
            exhibit: 'Savanna',
         }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onUnscheduleAllItemsClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(notices, []);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: Strings.itinerary.errors.unscheduleAllNothingScheduled,
   }]);
});


test('Test_ItineraryPanelContent_TestItineraryPanelContentBuildItineraryPanelContentShowsErrorFeedbackWhenUnscheduleAll_ExpectOk', async () => {
   let refreshed = false;
   const feedbackCalls = [];
   const notices = [];
   const { deps, getPlannerOptions } = _captureDayPlannerOptions({
      unscheduleAll: async () => {
         throw new TypeError(FAILED_TO_FETCH);
      },
      setActionFeedback: (feedback) => {
         feedbackCalls.push(feedback);
      },
      showNotice: (message) => {
         notices.push(message);
      },
   });

   ItineraryPanelContentView.buildItineraryPanelContent(
      {
         date: DATE_2026_06_15,
         animals: [{
            species: 'Tiger',
            exhibit: 'Savanna',
            start_time: TIME_10_00,
            end_time: TIME_10_30,
         }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         itineraryConfig: ITINERARY_CONFIG,
      },
      ZOO_HOURS,
      {
         onPanelRefresh: async () => {
            refreshed = true;
         },
         deps,
      }
   );

   await getPlannerOptions()?.onUnscheduleAllItemsClick?.();

   assert.equal(refreshed, true);
   assert.deepEqual(notices, []);
   assert.deepEqual(feedbackCalls, [{
      variant: 'error',
      message: FAILED_TO_FETCH,
   }]);
});
