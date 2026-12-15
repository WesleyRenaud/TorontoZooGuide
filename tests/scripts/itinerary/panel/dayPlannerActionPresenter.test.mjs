import assert from 'node:assert/strict';
import { afterEach, mock, test } from 'node:test';

import { DayPlannerActionFeedbackFragment } from '../../../../scripts/itinerary/panel/components/dayPlannerActionFeedbackFragment.js';
import { DayPlannerBuilder } from '../../../../scripts/itinerary/panel/components/dayPlannerBuilder.js';
import { DayPlannerActionAnnouncer } from '../../../../scripts/itinerary/panel/dayPlannerActionAnnouncer.js';
import { DayPlannerActionPresenter } from '../../../../scripts/itinerary/panel/dayPlannerActionPresenter.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { TimelineLayoutConstants } from '../../../../scripts/shared/timelineLayoutConstants.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const DATE_2026_06_20 = VisitDateValidator.isoDateString(2026, 6, 20);

installDomTestHooks();

afterEach(() => {
   mock.timers.reset();
   DayPlannerActionPresenter.setPendingDayPlannerActionFeedback(null);
   DayPlannerActionAnnouncer.liveRegion = null;
});


test('Test_SetPendingDayPlannerActionFeedback_TestConsume_ExpectOnce', () => {
   const feedback = {
      variant: 'success',
      message: Strings.itinerary.dayPlanner.unscheduleAllSuccess,
   };

   DayPlannerActionPresenter.setPendingDayPlannerActionFeedback(feedback);

   const first = DayPlannerActionPresenter.consumePendingDayPlannerActionFeedback();
   const second = DayPlannerActionPresenter.consumePendingDayPlannerActionFeedback();

   assert.deepEqual(first, feedback);
   assert.equal(second, null);
});


test('Test_AppendDayPlannerActionFeedbackBanner_TestSuccess_ExpectStatusBanner', () => {
   const slot = document.createElement('div');
   slot.className = 'itinerary-day-action-feedback-slot';
   const message = Strings.itinerary.dayPlanner.unscheduleAllSuccess;
   const variant = 'success';

   DayPlannerActionFeedbackFragment.appendDayPlannerActionFeedbackBanner(slot, {
      variant,
      message,
   }, {
      dismissMs: 10_000,
      fadeMs: TimelineLayoutConstants.DAY_PLANNER_ACTION_FEEDBACK_FADE_MS,
   });

   const banner = slot.querySelector(`.itinerary-day-action-feedback--${variant}`);

   assert.ok(banner);
   assert.equal(banner.textContent, message);
   assert.equal(banner.hasAttribute('role'), false);
   assert.equal(banner.hasAttribute('aria-live'), false);
});


test('Test_AppendDayPlannerActionFeedbackBanner_TestError_ExpectStatusBanner', () => {
   const slot = document.createElement('div');
   slot.className = 'itinerary-day-action-feedback-slot';
   const message = Strings.itinerary.errors.unscheduleAllNothingScheduled;
   const variant = 'error';

   DayPlannerActionFeedbackFragment.appendDayPlannerActionFeedbackBanner(slot, {
      variant,
      message,
   }, {
      dismissMs: 10_000,
      fadeMs: TimelineLayoutConstants.DAY_PLANNER_ACTION_FEEDBACK_FADE_MS,
   });

   const banner = slot.querySelector(`.itinerary-day-action-feedback--${variant}`);

   assert.ok(banner);
   assert.equal(banner.textContent, message);
   assert.equal(banner.hasAttribute('role'), false);
   assert.equal(banner.hasAttribute('aria-live'), false);
});


test('Test_MakeDayPlannerPreview_TestPendingFeedback_ExpectBelowButtons', () => {
   const message = Strings.itinerary.dayPlanner.unscheduleAllSuccess;
   const variant = 'success';
   DayPlannerActionPresenter.setPendingDayPlannerActionFeedback({
      variant,
      message,
   });

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      {
         date: DATE_2026_06_20,
         openTime: ZooClockTimeHelper.timeKeyString(9, 30),
         closeTime: ZooClockTimeHelper.timeKeyString(19, 0),
      },
      {
         animals: [{
            species: 'Amur Tiger',
            exhibit: 'Eurasia Wilds',
            start_time: ZooClockTimeHelper.timeKeyString(10, 0),
            end_time: ZooClockTimeHelper.timeKeyString(10, 30),
         }],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
      },
      {},
      {
         onScheduleItemClick: () => {},
         onRebuildScheduleClick: () => {},
         onUnscheduleAllItemsClick: () => {},
      }
   );

   const banner = planner.querySelector(`.itinerary-day-action-feedback--${variant}`);
   const buttonBar = planner.querySelector('.itinerary-day-schedule-actions');
   const feedbackSlot = planner.querySelector('.itinerary-day-action-feedback-slot');
   const scheduleActions = planner.querySelector('.itinerary-day-module-schedule-actions');

   assert.ok(banner);
   assert.equal(banner.textContent, message);
   assert.ok(feedbackSlot);
   assert.ok(feedbackSlot.contains(banner));
   assert.equal(feedbackSlot.hasAttribute('role'), false);
   assert.equal(feedbackSlot.hasAttribute('aria-live'), false);
   assert.equal(banner.hasAttribute('role'), false);
   assert.equal(banner.hasAttribute('aria-live'), false);
   assert.equal(scheduleActions?.querySelector('.itinerary-day-schedule-actions'), buttonBar);
   assert.equal(scheduleActions?.querySelector('.itinerary-day-action-feedback-slot'), feedbackSlot);
   assert.equal(DayPlannerActionPresenter.consumePendingDayPlannerActionFeedback(), null);
});


test('Test_MakeDayPlannerPreview_TestPendingFeedback_ExpectSingleLiveRegionEmptyThenAnnounced', (t) => {
   const pendingFrames = [];
   const originalRequestAnimationFrame = globalThis.requestAnimationFrame;
   globalThis.requestAnimationFrame = (callback) => {
      pendingFrames.push(callback);
      return pendingFrames.length;
   };
   t.after(() => {
      globalThis.requestAnimationFrame = originalRequestAnimationFrame;
   });

   const message = Strings.itinerary.dayPlanner.unscheduleAllSuccess;
   DayPlannerActionPresenter.setPendingDayPlannerActionFeedback({ variant: 'success', message });

   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      { date: DATE_2026_06_20 },
      { animals: [], attractions: [], guardiansTalks: [], wildEncounters: [] },
      {},
      {
         onScheduleItemClick: () => {},
         onRebuildScheduleClick: () => {},
      }
   );
   const liveRegions = document.body.children.filter((child) => child.getAttribute('role') === 'status');
   const liveRegionsInPlanner = planner.querySelectorAll('[aria-live], [role="status"]');

   assert.equal(liveRegions.length, 1);
   assert.equal(liveRegionsInPlanner.length, 0);
   assert.equal(liveRegions[Position.FIRST].textContent, '');

   pendingFrames.forEach((callback) => {
      callback();
   });

   assert.equal(liveRegions[Position.FIRST].textContent, message);
});


test('Test_MakeDayPlannerPreview_TestNoFeedback_ExpectReservedSlot', () => {
   const planner = DayPlannerBuilder.makeDayPlannerPreview(
      { date: DATE_2026_06_20 },
      {
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
      },
      {},
      {
         onScheduleItemClick: () => {},
         onRebuildScheduleClick: () => {},
      }
   );

   const scheduleActions = planner.querySelector('.itinerary-day-module-schedule-actions');
   const buttonBar = planner.querySelector('.itinerary-day-schedule-actions');
   const feedbackSlot = planner.querySelector('.itinerary-day-action-feedback-slot');

   assert.ok(scheduleActions);
   assert.ok(buttonBar);
   assert.ok(feedbackSlot);
   assert.equal(feedbackSlot.hasAttribute('aria-live'), false);
   assert.equal(scheduleActions.querySelector('.itinerary-day-action-feedback--success'), null);

   DayPlannerActionAnnouncer.ensureLiveRegion();

   assert.equal(document.body.children.filter((child) => child.getAttribute('role') === 'status').length, 1);
   assert.equal(DayPlannerActionAnnouncer.liveRegion.textContent, '');
});
