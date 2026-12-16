import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { DayPlannerScheduledPillOptions } from '../../../../../scripts/itinerary/panel/components/dayPlannerScheduledPillOptions.js';
import { DayPlannerScheduledPillOptionsBuilder } from '../../../../../scripts/itinerary/panel/components/dayPlannerScheduledPillOptionsBuilder.js';
import { ScheduledPillChecker } from '../../../../../scripts/itinerary/panel/components/scheduledPillChecker.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

test('Test_ResolveScheduledPillOptions_TestEmptyMenu_ExpectEmptyObject', () => {
   const originalBuild = DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems;
   const strings = { scheduledItemMenuAria: 'Menu' };

   DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = () => [];

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = originalBuild;
   });

   const options = DayPlannerScheduledPillOptions.resolveScheduledPillOptions({}, {}, strings);

   assert.deepEqual(options, {});
});


test('Test_ResolveScheduledPillOptions_TestMenuItems_ExpectAriaAndItems', () => {
   const originalBuild = DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems;
   const menuItems = [{ label: 'Remove' }];
   const menuAriaLabel = 'Menu';
   const strings = { scheduledItemMenuAria: menuAriaLabel };

   DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = () => menuItems;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = originalBuild;
   });

   const options = DayPlannerScheduledPillOptions.resolveScheduledPillOptions({}, {}, strings);

   assert.deepEqual(options, {
      menuAriaLabel,
      menuItems,
   });
});


test('Test_BuildGroupedScheduledPillItems_TestItems_ExpectMappedGroup', () => {
   const originalFlatten = DayPlannerScheduledPillOptionsBuilder.flattenScheduledItemsForPillGroup;
   const originalSort = ScheduledPillChecker.sortScheduledItemsForGroupDisplay;
   const originalBuild = DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems;
   const species = AFRICAN_LION;
   const startTime = ZooClockTimeHelper.timeKeyString(10, 0);
   const endTime = ZooClockTimeHelper.timeKeyString(11, 0);
   const menuItems = [{ label: 'Unschedule' }];
   const clickResult = 'clicked';
   const items = [{
      label: species,
      item: { start_time: startTime, end_time: endTime },
   }];

   DayPlannerScheduledPillOptionsBuilder.flattenScheduledItemsForPillGroup = (grouped) => grouped;
   ScheduledPillChecker.sortScheduledItemsForGroupDisplay = (grouped) => grouped;
   DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = () => menuItems;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptionsBuilder.flattenScheduledItemsForPillGroup = originalFlatten;
      ScheduledPillChecker.sortScheduledItemsForGroupDisplay = originalSort;
      DayPlannerScheduledPillOptionsBuilder.buildScheduledPillMenuItems = originalBuild;
   });

   const groupItems = DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems(
      items,
      {},
      {},
      () => () => clickResult
   );
   const firstItem = groupItems.at(Position.FIRST);

   assert.equal(groupItems.length, items.length);
   assert.equal(firstItem.label, species);
   assert.equal(firstItem.startTime, startTime);
   assert.equal(firstItem.endTime, endTime);
   assert.equal(firstItem.onLabelClick(), clickResult);
   assert.deepEqual(firstItem.menuItems, menuItems);
});


test('Test_ResolveGroupedScheduledPillOptions_TestSparseGroup_ExpectEmpty', () => {
   const originalBuildGrouped = DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems;
   const originalMerge = DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems;

   DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems = () => [{ label: AFRICAN_LION }];
   DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems = () => [];

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems = originalBuildGrouped;
      DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems = originalMerge;
   });

   const options = DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions([], {}, {});

   assert.deepEqual(options, {});
});


test('Test_ResolveGroupedScheduledPillOptions_TestMenusOrMany_ExpectOptions', () => {
   const originalBuildGrouped = DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems;
   const originalMerge = DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems;
   const groupItems = [
      { label: AFRICAN_LION },
      { label: TestPlaces.animals.AMUR_TIGER },
   ];
   const menuItems = [{ label: 'Remove' }];
   const menuAriaLabel = 'Group menu';

   DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems = () => groupItems;
   DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems = () => menuItems;

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptions.buildGroupedScheduledPillItems = originalBuildGrouped;
      DayPlannerScheduledPillOptionsBuilder.mergeScheduledPillMenuItems = originalMerge;
   });

   const options = DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions(
      [],
      {},
      { scheduledItemMenuAria: menuAriaLabel }
   );

   assert.deepEqual(options, {
      menuAriaLabel,
      menuItems,
      groupItems,
   });
});
