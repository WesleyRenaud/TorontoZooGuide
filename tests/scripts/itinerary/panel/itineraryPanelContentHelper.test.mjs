import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelContentHelper } from '../../../../scripts/itinerary/panel/itineraryPanelContentHelper.js';
import { ItineraryPanelFocus } from '../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_01 = VisitDateValidator.isoDateString(2026, 6, 1);

function _appendDayPlanner(deps) {
   const opens = [];
   const feedback = [];
   const refreshes = [];
   let capturedOptions;
   const dayPlannerView = document.createElement('div');
   const dayPlannerClass = 'day-planner';
   const genericErrorMessage = 'generic';

   ItineraryPanelContentHelper.appendDayPlannerViewWithHours(
      dayPlannerView,
      { open: ZooClockTimeHelper.displayString(9, 0), close: ZooClockTimeHelper.displayString(18, 0) },
      { animals: [], itineraryConfig: {} },
      {},
      {
         onPanelRefresh: async () => {
            refreshes.push(true);
         },
         deps: {
            openModule: (options) => {
               opens.push(options);
            },
            bulkSchedule: async () => ({ itinerary: { date: DATE_2026_06_01 } }),
            unscheduleAll: async () => ({ itinerary: { date: DATE_2026_06_01 } }),
            hasNotEnoughTimeIssue: () => false,
            setActionFeedback: (value) => {
               feedback.push(value);
            },
            buildEventTypes: () => ['animal'],
            buildScheduleHandlers: () => ({ unschedule: true }),
            makeDayPlanner: (_hours, _itin, _time, options) => {
               capturedOptions = options;
               const el = document.createElement('div');
               el.className = dayPlannerClass;
               return el;
            },
            genericErrorMessage,
            ...deps,
         },
      }
   );

   return {
      capturedOptions,
      dayPlannerClass,
      dayPlannerView,
      feedback,
      genericErrorMessage,
      opens,
      refreshes,
   };
}

installDomTestHooks();


test('Test_AppendDayPlannerViewWithHours_TestScheduleItemClick_ExpectModuleOpened', async () => {
   const { capturedOptions, dayPlannerClass, dayPlannerView, opens, refreshes } = _appendDayPlanner();

   capturedOptions.onScheduleItemClick();
   const opened = opens.at(Position.FIRST);

   await opened.onScheduled();

   assert.equal(dayPlannerView.children.at(Position.FIRST).className, dayPlannerClass);
   assert.equal(opens.length, Position.SECOND);
   assert.ok(opened);
   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_SCHEDULE_ITEM);
   assert.equal(refreshes.length, Position.SECOND);
   ItineraryPanelFocus.clear();
});


test('Test_AppendDayPlannerViewWithHours_TestRebuildSuccess_ExpectPanelRefreshed', async () => {
   const { capturedOptions, refreshes } = _appendDayPlanner();

   await capturedOptions.onRebuildScheduleClick();

   assert.ok(refreshes.length >= Position.SECOND);
});


test('Test_AppendDayPlannerViewWithHours_TestRebuildError_ExpectErrorFeedback', async () => {
   const errorMessage = 'nope';
   const errorType = ItineraryErrorType.SAVE_FAILED;
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => ({ errorType, message: errorMessage }),
      unscheduleAll: async () => ({}),
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   await capturedOptions.onRebuildScheduleClick();
   const errorFeedback = feedback.find((entry) => entry?.variant === 'error' && entry?.message === errorMessage);

   assert.ok(errorFeedback);
});


test('Test_AppendDayPlannerViewWithHours_TestNotEnoughTime_ExpectErrorFeedback', async () => {
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => ({ issues: [ItineraryErrorType.BULK_SCHEDULE_ITINERARY_NOT_ENOUGH_TIME] }),
      unscheduleAll: async () => ({}),
      hasNotEnoughTimeIssue: () => true,
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   await capturedOptions.onRebuildScheduleClick();
   const errorFeedback = feedback.find((entry) => entry?.variant === 'error');

   assert.ok(errorFeedback);
});


test('Test_AppendDayPlannerViewWithHours_TestRebuildThrows_ExpectErrorFeedback', async () => {
   const originalError = console.error;
   const failure = new Error('rebuild boom');
   console.error = () => {};
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => {
         throw failure;
      },
      unscheduleAll: async () => ({}),
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   using cleanup = deferCleanup(() => {
      console.error = originalError;
   });

   await capturedOptions.onRebuildScheduleClick();
   const errorFeedback = feedback.find((entry) => entry?.message === failure.message);

   assert.ok(errorFeedback);
});


test('Test_AppendDayPlannerViewWithHours_TestUnscheduleError_ExpectErrorFeedback', async () => {
   const errorMessage = 'unschedule failed';
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => ({}),
      unscheduleAll: async () => ({ errorType: ItineraryErrorType.SAVE_FAILED, message: errorMessage }),
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   await capturedOptions.onUnscheduleAllItemsClick();
   const errorFeedback = feedback.find((entry) => entry?.message === errorMessage);

   assert.ok(errorFeedback);
});


test('Test_AppendDayPlannerViewWithHours_TestUnscheduleSuccess_ExpectSuccessFeedback', async () => {
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => ({}),
      unscheduleAll: async () => ({}),
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   await capturedOptions.onUnscheduleAllItemsClick();
   const successFeedback = feedback.find((entry) => entry?.variant === 'success');

   assert.ok(successFeedback);
});


test('Test_AppendDayPlannerViewWithHours_TestUnscheduleThrows_ExpectErrorFeedback', async () => {
   const originalError = console.error;
   const failure = new Error('unschedule boom');
   console.error = () => {};
   const { capturedOptions, feedback } = _appendDayPlanner({
      bulkSchedule: async () => ({}),
      unscheduleAll: async () => {
         throw failure;
      },
      buildEventTypes: () => [],
      buildScheduleHandlers: () => ({}),
   });

   using cleanup = deferCleanup(() => {
      console.error = originalError;
   });

   await capturedOptions.onUnscheduleAllItemsClick();
   const errorFeedback = feedback.find((entry) => entry?.message === failure.message);

   assert.ok(errorFeedback);
});
