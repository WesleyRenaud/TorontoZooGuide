import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ScheduledTimelineView } from '../../../../../scripts/itinerary/panel/components/scheduledTimelineView.js';
import { ScheduledPillPresenter } from '../../../../../scripts/itinerary/panel/scheduledPillPresenter.js';
import { TimelineLayoutConstants } from '../../../../../scripts/shared/timelineLayoutConstants.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const TUNDRA_GRILL = 'Tundra Grill';

installDomTestHooks();


test('Test_MakeScheduledPill_TestLongerVisit_ExpectExtendedLayout', () => {
   const label = TUNDRA_GRILL;
   const durationMinutes = TimelineLayoutConstants.EXTENDED_SCHEDULED_PILL_MINUTES + 10;

   const pill = ScheduledTimelineView.makeScheduledPill(label, durationMinutes, {
      menuItems: [
         { label: 'Unschedule', onAction: () => {} },
         { label: 'Remove', onAction: () => {} },
      ],
      menuAriaLabel: 'Menu',
   });

   assert.equal(
      pill.classList.contains('itinerary-day-scheduled-pill--extended'),
      ScheduledPillPresenter.isExtendedScheduledPill(durationMinutes)
   );
   assert.ok(pill.querySelector('.itinerary-day-scheduled-pill-header'));
   assert.equal(pill.querySelector('.itinerary-day-scheduled-pill-time-range'), null);
});


test('Test_MakeScheduledPill_TestGroupedItems_ExpectNoTimeRange', () => {
   const gibbon = 'White-Handed Gibbon';
   const snake = 'Tentacled Snake';
   const startTime = ZooClockTimeHelper.timeKeyString(10, 31, 30);
   const durationMinutes = TimelineLayoutConstants.EXTENDED_SCHEDULED_PILL_MINUTES + 6;
   const endTime = ZooClockTimeHelper.timeKeyString(10, 36, 30);
   const groupItems = [
      {
         label: gibbon,
         startTime,
         endTime,
      },
      {
         label: snake,
         startTime: ZooClockTimeHelper.timeKeyString(10, 27, 30),
         endTime: startTime,
      },
   ];

   const pill = ScheduledTimelineView.makeScheduledPill(
      `${gibbon} + 29`,
      durationMinutes,
      {
         groupItems,
      }
   );

   assert.ok(pill.classList.contains('itinerary-day-scheduled-pill--grouped'));
   assert.equal(pill.querySelector('.itinerary-day-scheduled-pill-time-range'), null);
});


test('Test_MakeScheduledPill_TestShortVisit_ExpectCompactLayout', () => {
   const label = AFRICAN_LION;
   const durationMinutes = TimelineLayoutConstants.EXTENDED_SCHEDULED_PILL_MINUTES - 15;
   const menuItems = [{ label: 'Unschedule', onAction: () => {} }];

   const pill = ScheduledTimelineView.makeScheduledPill(label, durationMinutes, {
      menuItems,
   });

   assert.equal(
      pill.querySelectorAll('.itinerary-day-open-pill-menu-item').length,
      menuItems.length
   );
   assert.equal(
      pill.classList.contains('itinerary-day-scheduled-pill--extended'),
      ScheduledPillPresenter.isExtendedScheduledPill(durationMinutes)
   );
   assert.equal(pill.querySelector('.itinerary-day-scheduled-pill-time-range'), null);
});


test('Test_MakeScheduledPill_TestEmptyLabel_ExpectNull', () => {
   const durationMinutes = TimelineLayoutConstants.EXTENDED_SCHEDULED_PILL_MINUTES - 15;

   const pill = ScheduledTimelineView.makeScheduledPill('', durationMinutes);

   assert.equal(pill, null);
});


test('Test_MakeScheduledPill_TestZeroDuration_ExpectNull', () => {
   const label = TUNDRA_GRILL;
   const durationMinutes = 0;

   const pill = ScheduledTimelineView.makeScheduledPill(label, durationMinutes);

   assert.equal(pill, null);
});


test('Test_MakeScheduledPill_TestMenuless_ExpectPlainPill', () => {
   const label = AFRICAN_LION;
   const durationMinutes = TimelineLayoutConstants.EXTENDED_SCHEDULED_PILL_MINUTES - 15;

   const pill = ScheduledTimelineView.makeScheduledPill(label, durationMinutes);

   assert.ok(pill);
   assert.equal(pill.querySelectorAll('.itinerary-day-open-pill-menu-item').length, 0);
});
