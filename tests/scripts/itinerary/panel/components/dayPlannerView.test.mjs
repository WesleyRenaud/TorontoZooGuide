import assert from 'node:assert/strict';
import test from 'node:test';

import { DayPlannerView } from '../../../../../scripts/itinerary/panel/components/dayPlannerView.js';
import { ItemRowDescriptionHelper } from '../../../../../scripts/itinerary/panel/components/itemRowDescriptionHelper.js';
import { DayPlannerController } from '../../../../../scripts/itinerary/panel/components/dayPlannerController.js';
import { DayPlannerPreviewBuilder } from '../../../../../scripts/itinerary/panel/components/dayPlannerPreviewBuilder.js';
import { DayPlannerTimelinePillAppender } from '../../../../../scripts/itinerary/panel/components/dayPlannerTimelinePillAppender.js';
import { DayPlannerTimelineView } from '../../../../../scripts/itinerary/panel/components/dayPlannerTimelineView.js';
import { ScheduledPillRenderBuilder } from '../../../../../scripts/itinerary/panel/components/scheduledPillRenderBuilder.js';
import { DayPlannerScheduleController } from '../../../../../scripts/itinerary/panel/dayPlannerScheduleController.js';
import { DayPlannerScheduledItems } from '../../../../../scripts/itinerary/panel/dayPlannerScheduledItems.js';
import { DayPlannerTimelineRenderer } from '../../../../../scripts/itinerary/panel/dayPlannerTimelineRenderer.js';
import { VisitDateFormatter } from '../../../../../scripts/visitDates/visitDateFormatter.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);
const DATE_2026_09_11 = VisitDateValidator.isoDateString(2026, 9, 11);
const TIME_09_30 = ZooClockTimeHelper.timeKeyString(9, 30);
const TIME_16_30 = ZooClockTimeHelper.timeKeyString(16, 30);
const TIME_19_00 = ZooClockTimeHelper.timeKeyString(19, 0);
const _MORNING_SLOT = ZooClockTimeHelper.parseMinutes('9:30');
const _NEXT_SLOT = ZooClockTimeHelper.parseMinutes(ZooClockTimeHelper.timeKeyString(10, 0));

installDomTestHooks();


function _collectDescendants(root) {
   const found = [];
   const stack = Array.from(root.children || []);

   while (stack.length > 0) {
      const current = stack.shift();

      found.push(current);

      const children = current.children;

      if (!children) {
         continue;
      }

      const nested = Array.from(children);

      for (let index = 0; index < nested.length; index += 1) {
         stack.push(nested[index]);
      }
   }

   return found;
}


function _isTabbable(node) {
   if (node.disabled) {
      return false;
   }

   if (node.hidden) {
      return false;
   }

   if (node.getAttribute('tabindex') === '-1') {
      return false;
   }

   const tagName = String(node.tagName || '').toUpperCase();

   if (tagName === 'A' || tagName === 'BUTTON' || tagName === 'INPUT' || tagName === 'SELECT' || tagName === 'TEXTAREA') {
      return true;
   }

   if (node.getAttribute('tabindex') !== null) {
      return true;
   }

   return node.getAttribute('role') === 'button';
}


function _tabbableDescendants(root) {
   const tabbable = [];
   const nodes = _collectDescendants(root);

   for (let index = 0; index < nodes.length; index += 1) {
      if (_isTabbable(nodes[index])) {
         tabbable.push(nodes[index]);
      }
   }

   return tabbable;
}


function _stubPreviewDeps({
   timelineSlotStarts = [],
   scheduledSection = null,
   unscheduledSection = null,
} = {}) {
   const originals = {
      formatLong: VisitDateFormatter.formatLong,
      makeDayPlannerControls: DayPlannerController.makeDayPlannerControls,
      parseClockTimeMinutes: DayPlannerScheduleController.parseClockTimeMinutes,
      resolveDayPlannerTimelineStartMinutes: DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes,
      buildHalfHourSlotStarts: DayPlannerScheduleController.buildHalfHourSlotStarts,
      formatMinutesAsClockTime: DayPlannerScheduleController.formatMinutesAsClockTime,
      buildItineraryTimeMarkers: DayPlannerTimelineRenderer.buildItineraryTimeMarkers,
      buildTimelineSlotStarts: DayPlannerPreviewBuilder.buildTimelineSlotStarts,
      buildMarkersByAnchorSlot: DayPlannerTimelineRenderer.buildMarkersByAnchorSlot,
      buildScheduledItemRowsContext: DayPlannerScheduledItems.buildScheduledItemRowsContext,
      planScheduledPillRenderGroupsByAnchor: ScheduledPillRenderBuilder.planScheduledPillRenderGroupsByAnchor,
      appendScheduleActionButtons: DayPlannerPreviewBuilder.appendScheduleActionButtons,
      makeUnavailableMessage: DayPlannerTimelineView.makeUnavailableMessage,
      makeTimelineRow: DayPlannerTimelineView.makeTimelineRow,
      appendTimelineBoundaryLabel: DayPlannerTimelineView.appendTimelineBoundaryLabel,
      appendItineraryTimeMarkers: DayPlannerTimelinePillAppender.appendItineraryTimeMarkers,
      appendScheduledItems: DayPlannerTimelineView.appendScheduledItems,
      resolveTimelinePillLabel: DayPlannerTimelineRenderer.resolveTimelinePillLabel,
      makeItemsListSection: DayPlannerPreviewBuilder.makeItemsListSection,
      buildScheduledItinerary: DayPlannerScheduledItems.buildScheduledItinerary,
      buildUnscheduledItinerary: DayPlannerScheduledItems.buildUnscheduledItinerary,
   };

   VisitDateFormatter.formatLong = () => VisitDateFormatter.displayMonthDayYear(2026, 6, 15);
   DayPlannerController.makeDayPlannerControls = () => {
      const el = document.createElement('div');
      el.className = 'controls';
      return el;
   };
   DayPlannerScheduleController.parseClockTimeMinutes = (value) => ZooClockTimeHelper.parseMinutes(value);
   DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes = () => _MORNING_SLOT;
   DayPlannerScheduleController.buildHalfHourSlotStarts = () => [_MORNING_SLOT, _NEXT_SLOT];
   DayPlannerScheduleController.formatMinutesAsClockTime = (minutes) => `${minutes}`;
   DayPlannerTimelineRenderer.buildItineraryTimeMarkers = () => [];
   DayPlannerPreviewBuilder.buildTimelineSlotStarts = () => timelineSlotStarts;
   DayPlannerTimelineRenderer.buildMarkersByAnchorSlot = () => new Map();
   DayPlannerScheduledItems.buildScheduledItemRowsContext = () => ({
      itemsByStart: new Map(),
   });
   ScheduledPillRenderBuilder.planScheduledPillRenderGroupsByAnchor = () => new Map([
      [_MORNING_SLOT, [{ label: 'African Lion' }]],
   ]);
   DayPlannerPreviewBuilder.appendScheduleActionButtons = (bar) => {
      bar.appendChild(document.createElement('button'));
   };
   DayPlannerTimelineView.makeUnavailableMessage = (message) => {
      const el = document.createElement('div');
      el.className = 'unavailable';
      el.textContent = message;
      return el;
   };
   DayPlannerTimelineView.makeTimelineRow = (label) => {
      const timeCell = document.createElement('div');
      timeCell.className = 'time';
      timeCell.textContent = label;
      return [timeCell, document.createElement('div')];
   };
   DayPlannerTimelineView.appendTimelineBoundaryLabel = () => {};
   DayPlannerTimelinePillAppender.appendItineraryTimeMarkers = () => {};
   DayPlannerTimelineView.appendScheduledItems = () => {};
   DayPlannerTimelineRenderer.resolveTimelinePillLabel = () => 'Open';
   DayPlannerPreviewBuilder.makeItemsListSection = (_itinerary, title) => {
      if (title.includes('Scheduled') && scheduledSection) {
         return scheduledSection;
      }
      if (title.includes('Unscheduled') && unscheduledSection) {
         return unscheduledSection;
      }
      return null;
   };
   DayPlannerScheduledItems.buildScheduledItinerary = () => ({ animals: [] });
   DayPlannerScheduledItems.buildUnscheduledItinerary = () => ({ animals: [] });

   return () => {
      VisitDateFormatter.formatLong = originals.formatLong;
      DayPlannerController.makeDayPlannerControls = originals.makeDayPlannerControls;
      DayPlannerScheduleController.parseClockTimeMinutes = originals.parseClockTimeMinutes;
      DayPlannerScheduleController.resolveDayPlannerTimelineStartMinutes = originals.resolveDayPlannerTimelineStartMinutes;
      DayPlannerScheduleController.buildHalfHourSlotStarts = originals.buildHalfHourSlotStarts;
      DayPlannerScheduleController.formatMinutesAsClockTime = originals.formatMinutesAsClockTime;
      DayPlannerTimelineRenderer.buildItineraryTimeMarkers = originals.buildItineraryTimeMarkers;
      DayPlannerPreviewBuilder.buildTimelineSlotStarts = originals.buildTimelineSlotStarts;
      DayPlannerTimelineRenderer.buildMarkersByAnchorSlot = originals.buildMarkersByAnchorSlot;
      DayPlannerScheduledItems.buildScheduledItemRowsContext = originals.buildScheduledItemRowsContext;
      ScheduledPillRenderBuilder.planScheduledPillRenderGroupsByAnchor = originals.planScheduledPillRenderGroupsByAnchor;
      DayPlannerPreviewBuilder.appendScheduleActionButtons = originals.appendScheduleActionButtons;
      DayPlannerTimelineView.makeUnavailableMessage = originals.makeUnavailableMessage;
      DayPlannerTimelineView.makeTimelineRow = originals.makeTimelineRow;
      DayPlannerTimelineView.appendTimelineBoundaryLabel = originals.appendTimelineBoundaryLabel;
      DayPlannerTimelinePillAppender.appendItineraryTimeMarkers = originals.appendItineraryTimeMarkers;
      DayPlannerTimelineView.appendScheduledItems = originals.appendScheduledItems;
      DayPlannerTimelineRenderer.resolveTimelinePillLabel = originals.resolveTimelinePillLabel;
      DayPlannerPreviewBuilder.makeItemsListSection = originals.makeItemsListSection;
      DayPlannerScheduledItems.buildScheduledItinerary = originals.buildScheduledItinerary;
      DayPlannerScheduledItems.buildUnscheduledItinerary = originals.buildUnscheduledItinerary;
   };
}


test('Test_MakeDayPlannerPreview_TestNoSlots_ExpectUnavailableMessage', () => {
   const restore = _stubPreviewDeps({ timelineSlotStarts: [] });

   using cleanup = deferCleanup(() => restore());

   const root = DayPlannerView.makeDayPlannerPreview(
      { date: DATE_2026_06_15 },
      {},
      {},
      {
         onScheduleItemClick: () => {},
         onRebuildScheduleClick: () => {},
      }
   );
   const scheduleActions = root.querySelector('.itinerary-day-module-schedule-actions');

   assert.equal(root.className, 'itinerary-day-planner-content');
   assert.ok(root.querySelector('.unavailable'));
   assert.ok(scheduleActions);
   assert.ok(scheduleActions.children.length > 0);
   assert.equal(root.querySelector('.itinerary-day-timeline'), null);
});


test('Test_MakeDayPlannerPreview_TestSlots_ExpectTimelineAndLists', () => {
   const scheduled = document.createElement('div');
   scheduled.className = 'scheduled-list';
   const unscheduled = document.createElement('div');
   unscheduled.className = 'unscheduled-list';
   const restore = _stubPreviewDeps({
      timelineSlotStarts: [_MORNING_SLOT, _NEXT_SLOT],
      scheduledSection: scheduled,
      unscheduledSection: unscheduled,
   });

   using cleanup = deferCleanup(() => restore());

   const root = DayPlannerView.makeDayPlannerPreview(
      {
         date: DATE_2026_06_15,
         earlyAdmissionTime: ZooClockTimeHelper.timeKeyString(9, 0),
         openTime: TIME_09_30,
         lastAdmissionTime: ZooClockTimeHelper.timeKeyString(18, 0),
         closeTime: TIME_19_00,
      },
      { itineraryConfig: { visitBoundaryEventTypes: {} } },
      {},
      { scheduleHandlers: { onRemoveItineraryItem: () => {} } }
   );

   assert.ok(root.querySelector('.itinerary-day-timeline'));
   assert.ok(root.querySelector('.scheduled-list'));
   assert.ok(root.querySelector('.unscheduled-list'));
   assert.ok(root.querySelector('.controls'));
});


test('Test_MakeDayPlannerPreview_TestInvalidHoursObject_ExpectUsesEmptyHours', () => {
   const restore = _stubPreviewDeps({ timelineSlotStarts: [] });

   using cleanup = deferCleanup(() => restore());

   const root = DayPlannerView.makeDayPlannerPreview('not-an-object', {});

   assert.ok(root.querySelector('.unavailable'));
});


test('Test_MakeDayPlannerPreview_TestNoItineraryDate_ExpectDoesNotUseHoursDate', () => {
   const formatCalls = [];
   const restore = _stubPreviewDeps({ timelineSlotStarts: [] });

   VisitDateFormatter.formatLong = (value, locale) => {
      formatCalls.push({ value, locale });
      return value ? `formatted:${value}` : '';
   };

   using cleanup = deferCleanup(() => restore());

   DayPlannerView.makeDayPlannerPreview(
      { date: DATE_2026_09_11, openTime: TIME_09_30, closeTime: TIME_16_30 },
      { date: '' }
   );

   assert.deepEqual(formatCalls, [{ value: '', locale: 'en-CA' }]);
});


test('Test_MakeDayPlannerPreview_TestItineraryDate_ExpectFormatsItineraryDate', () => {
   const itineraryDate = VisitDateValidator.isoDateString(2026, 9, 20);
   const formatCalls = [];
   const restore = _stubPreviewDeps({ timelineSlotStarts: [] });

   VisitDateFormatter.formatLong = (value, locale) => {
      formatCalls.push({ value, locale });
      return `formatted:${value}`;
   };

   using cleanup = deferCleanup(() => restore());

   DayPlannerView.makeDayPlannerPreview(
      { date: DATE_2026_09_11, openTime: TIME_09_30, closeTime: TIME_16_30 },
      { date: itineraryDate }
   );

   assert.deepEqual(formatCalls, [{ value: itineraryDate, locale: 'en-CA' }]);
});


test('Test_MakeDayPlannerPreview_TestTimelineFocusables_ExpectExcludedFromTabOrder', () => {
   const restore = _stubPreviewDeps({
      timelineSlotStarts: [_MORNING_SLOT, _NEXT_SLOT],
   });

   DayPlannerTimelineView.appendScheduledItems = (gridLine) => {
      const menuButton = document.createElement('button');
      const speciesLink = document.createElement('span');

      menuButton.type = 'button';
      speciesLink.setAttribute('role', 'button');
      speciesLink.setAttribute('tabindex', '0');
      gridLine.appendChild(menuButton);
      gridLine.appendChild(speciesLink);
   };

   DayPlannerTimelinePillAppender.appendItineraryTimeMarkers = (gridLine) => {
      const markerButton = document.createElement('button');

      markerButton.type = 'button';
      gridLine.appendChild(markerButton);
   };

   using cleanup = deferCleanup(() => restore());

   const root = DayPlannerView.makeDayPlannerPreview(
      {
         openTime: TIME_09_30,
         closeTime: TIME_19_00,
      },
      {},
      {},
      { scheduleHandlers: { onRemoveItineraryItem: () => {} } }
   );
   const timeline = root.querySelector('.itinerary-day-timeline');
   const buttons = timeline.querySelectorAll('button');

   assert.equal(timeline.getAttribute('aria-hidden'), 'true');
   assert.ok(buttons.length > 0);
   assert.equal(_tabbableDescendants(timeline).length, 0);
});


test('Test_MakeDayPlannerPreview_TestScheduledItems_ExpectApproximateStartTimeFlag', () => {
   const restore = _stubPreviewDeps({
      timelineSlotStarts: [_MORNING_SLOT, _NEXT_SLOT],
   });
   const stubMakeItemsListSection = DayPlannerPreviewBuilder.makeItemsListSection;
   const capturedOptions = [];

   DayPlannerPreviewBuilder.makeItemsListSection = (itinerary, title, options) => {
      capturedOptions.push(options);
      return stubMakeItemsListSection(itinerary, title, options);
   };

   using cleanup = deferCleanup(() => restore());

   DayPlannerView.makeDayPlannerPreview(
      {
         openTime: TIME_09_30,
         closeTime: TIME_19_00,
      },
      {},
      {},
      { scheduleHandlers: { onRemoveItineraryItem: () => {} } }
   );

   assert.equal(capturedOptions.length, 2);
   assert.equal(capturedOptions[0].includeApproximateStartTime, true);
   assert.equal(capturedOptions[0].rowIdScope, ItemRowDescriptionHelper.SCOPE_SCHEDULED);
   assert.equal(capturedOptions[1].includeApproximateStartTime, undefined);
   assert.equal(capturedOptions[1].rowIdScope, ItemRowDescriptionHelper.SCOPE_UNSCHEDULED);
});
