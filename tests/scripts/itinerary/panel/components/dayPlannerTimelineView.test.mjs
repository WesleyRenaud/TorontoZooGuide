import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { DayPlannerTimelineView } from '../../../../../scripts/itinerary/panel/components/dayPlannerTimelineView.js';
import { DayPlannerScheduledPillOptions } from '../../../../../scripts/itinerary/panel/components/dayPlannerScheduledPillOptions.js';
import { DayPlannerTimelinePillAppender } from '../../../../../scripts/itinerary/panel/components/dayPlannerTimelinePillAppender.js';
import { ItemButtonName } from '../../../../../scripts/shared/itemButtonName.js';
import { ItineraryPillView } from '../../../../../scripts/itinerary/panel/components/itineraryPillView.js';
import { SpeciesFragment } from '../../../../../scripts/overlays/speciesFragment.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ScheduleItemKind } from '../../../../../scripts/shared/enums/scheduleItemKind.js';
import { RegionColors } from '../../../../../scripts/shared/regionColors.js';
import { TimelineLayoutConstants } from '../../../../../scripts/shared/timelineLayoutConstants.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;

installDomTestHooks();


function _makeTimelineGridLine() {
   const timeline = createDomNode('div', 'itinerary-day-timeline');
   const gridLine = createDomNode('div', 'itinerary-day-grid-line');

   timeline.appendChild(gridLine);

   return { gridLine };
}


function _makeEventCardRow(className = 'itin-panel-item') {
   return createDomNode('div', className);
}


test('Test_AttachScheduledEventCardMenu_TestMissingRow_ExpectNoOp', () => {
   DayPlannerTimelineView.attachScheduledEventCardMenu(null, { menuItems: [{ label: 'Remove' }] });
});


test('Test_AttachScheduledEventCardMenu_TestEmptyItems_ExpectNoOp', () => {
   const row = document.createElement('div');

   DayPlannerTimelineView.attachScheduledEventCardMenu(row, { menuItems: [] });

   assert.equal(row.children.length, 0);
});


test('Test_AttachScheduledEventCardMenu_TestItems_ExpectMenuBound', () => {
   const originalBuild = ItineraryPillView.buildPillMenuNodes;
   const originalBind = ItineraryPillView.bindPillMenu;
   const binds = [];

   ItineraryPillView.buildPillMenuNodes = () => ({
      menu: document.createElement('div'),
      menuButton: document.createElement('button'),
      menuPanel: document.createElement('div'),
   });
   ItineraryPillView.bindPillMenu = (...args) => {
      binds.push(args);
   };

   using cleanup = deferCleanup(() => {
      ItineraryPillView.buildPillMenuNodes = originalBuild;
      ItineraryPillView.bindPillMenu = originalBind;
   });

   const row = document.createElement('div');
   DayPlannerTimelineView.attachScheduledEventCardMenu(row, {
      menuAriaLabel: 'Menu',
      menuItems: [{ label: 'Unschedule', onAction: () => {} }],
   });

   assert.ok(row.classList.contains('itinerary-day-event-card--with-menu'));
   assert.equal(binds.length, 1);
});


test('Test_AttachScheduledEventCardMenu_TestItemName_ExpectLabelFromTemplate', () => {
   const menuAriaLabel = 'Options for {name}';
   const itemName = 'Test Item';
   const row = document.createElement('div');
   const nameElement = document.createElement('div');

   nameElement.className = 'itin-panel-name';
   nameElement.textContent = itemName;
   row.appendChild(nameElement);

   DayPlannerTimelineView.attachScheduledEventCardMenu(row, {
      menuAriaLabel,
      menuItems: [{ label: 'Remove', onAction: () => {} }],
   });

   const menuButton = row.querySelector('.itinerary-day-open-pill-menu-btn');

   assert.equal(
      menuButton.getAttribute('aria-label'),
      ItemButtonName.fromTemplate(menuAriaLabel, itemName)
   );
   assert.notEqual(
      menuButton.getAttribute('aria-label'),
      menuAriaLabel
   );
});


test('Test_MakeScheduledItemBlock_TestOffsetAndColors_ExpectBlock', () => {
   const originalApply = RegionColors.applyRegionColorsToElement;
   const originalResolve = RegionColors.resolveRegionColorSlugForScheduledItem;
   const originalAttach = DayPlannerTimelineView.attachScheduledEventCardMenu;
   const offsetFraction = 0.25;
   const applies = [];

   RegionColors.resolveRegionColorSlugForScheduledItem = () => 'africa';
   RegionColors.applyRegionColorsToElement = (...args) => {
      applies.push(args);
   };
   DayPlannerTimelineView.attachScheduledEventCardMenu = () => {};

   using cleanup = deferCleanup(() => {
      RegionColors.applyRegionColorsToElement = originalApply;
      RegionColors.resolveRegionColorSlugForScheduledItem = originalResolve;
      DayPlannerTimelineView.attachScheduledEventCardMenu = originalAttach;
   });

   const row = document.createElement('div');
   const block = DayPlannerTimelineView.makeScheduledItemBlock(
      row,
      TimelineLayoutConstants.TIMELINE_SLOT_MINUTES * 2,
      offsetFraction,
      { menuItems: [] },
      { species: AFRICAN_LION }
   );

   assert.equal(block.className, 'itinerary-day-event');
   assert.equal(block.getAttribute('data-offset-fraction'), String(offsetFraction));
   assert.ok(row.classList.contains('itinerary-day-event-card'));
   assert.equal(applies.length, 1);
});


test('Test_UsesScheduledTimelineEventBlock_TestMatchingKind_ExpectTrue', () => {
   const original = ScheduleItemKind.usesScheduledTimelineEventCard;
   const scheduleItemKind = ScheduleItemKind.ANIMAL.itemType;

   ScheduleItemKind.usesScheduledTimelineEventCard = (kind) => kind === scheduleItemKind;

   using cleanup = deferCleanup(() => {
      ScheduleItemKind.usesScheduledTimelineEventCard = original;
   });

   const usesBlock = DayPlannerTimelineView.usesScheduledTimelineEventBlock({
      row: document.createElement('div'),
      scheduleItemKind,
   });

   assert.equal(usesBlock, true);
});


test('Test_UsesScheduledTimelineEventBlock_TestMissingRow_ExpectFalse', () => {
   const original = ScheduleItemKind.usesScheduledTimelineEventCard;
   const scheduleItemKind = ScheduleItemKind.ANIMAL.itemType;

   ScheduleItemKind.usesScheduledTimelineEventCard = (kind) => kind === scheduleItemKind;

   using cleanup = deferCleanup(() => {
      ScheduleItemKind.usesScheduledTimelineEventCard = original;
   });

   const usesBlock = DayPlannerTimelineView.usesScheduledTimelineEventBlock({
      scheduleItemKind,
   });

   assert.equal(usesBlock, false);
});


test('Test_ResolveRenderGroupLabel_TestGroupedLabel_ExpectLabel', () => {
   const label = 'Grouped';
   const group = { label, items: [{ label: AFRICAN_LION }] };

   const groupLabel = DayPlannerTimelineView.resolveRenderGroupLabel(group);

   assert.equal(groupLabel, label);
});


test('Test_ResolveRenderGroupLabel_TestFirstItem_ExpectItemLabel', () => {
   const lion = AFRICAN_LION;
   const items = [{ label: lion }, { label: AMUR_TIGER }];

   const groupLabel = DayPlannerTimelineView.resolveRenderGroupLabel({ items });

   assert.equal(groupLabel, lion);
});


test('Test_ResolveRenderGroupItem_TestFirst_ExpectSpecies', () => {
   const species = AFRICAN_LION;
   const group = {
      items: [
         { item: { species } },
         { item: { species: AMUR_TIGER } },
      ],
   };

   const item = DayPlannerTimelineView.resolveRenderGroupItem(group);

   assert.equal(item?.species, species);
});


test('Test_ResolveRenderGroupLabelClick_TestGrouped_ExpectNull', () => {
   const group = {
      items: [
         { scheduleItemKind: ScheduleItemKind.ANIMAL.itemType, item: { species: AFRICAN_LION } },
         { scheduleItemKind: ScheduleItemKind.ANIMAL.itemType, item: { species: AMUR_TIGER } },
      ],
   };

   const onClick = DayPlannerTimelineView.resolveRenderGroupLabelClick(group);

   assert.equal(onClick, null);
});


test('Test_ResolveRenderGroupLabelClick_TestSingleAnimal_ExpectOpensOverlay', () => {
   const species = AFRICAN_LION;
   const singleAnimal = {
      items: [{
         scheduleItemKind: ScheduleItemKind.ANIMAL.itemType,
         item: { species },
      }],
   };
   const originalOpen = SpeciesFragment.openAnimalSpeciesOverlay;
   const opens = [];

   SpeciesFragment.openAnimalSpeciesOverlay = (item) => {
      opens.push(item.species);
   };

   using cleanup = deferCleanup(() => {
      SpeciesFragment.openAnimalSpeciesOverlay = originalOpen;
   });

   DayPlannerTimelineView.resolveRenderGroupLabelClick(singleAnimal)?.();

   assert.deepEqual(opens, [species]);
});


test('Test_ResolveRenderGroupLabelClick_TestAttraction_ExpectNull', () => {
   const attraction = {
      items: [{
         scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
         item: { name: TestPlaces.attractions.CONSERVATION_CAROUSEL },
      }],
   };

   const onClick = DayPlannerTimelineView.resolveRenderGroupLabelClick(attraction);

   assert.equal(onClick, null);
});


test('Test_ResolveScheduledItemLabelClick_TestAttraction_ExpectNull', () => {
   const onClick = DayPlannerTimelineView.resolveScheduledItemLabelClick({
      scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
   });

   assert.equal(onClick, null);
});


test('Test_ResolveRenderGroupPillOptions_TestSingle_ExpectDelegates', () => {
   const originalSingle = DayPlannerScheduledPillOptions.resolveScheduledPillOptions;
   const originalGrouped = DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions;
   const label = AFRICAN_LION;
   const calls = [];

   DayPlannerScheduledPillOptions.resolveScheduledPillOptions = (...args) => {
      calls.push(['single', args.at(Position.FIRST).label]);
      return { menuItems: [] };
   };
   DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions = () => ({ menuItems: [] });

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptions.resolveScheduledPillOptions = originalSingle;
      DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions = originalGrouped;
   });

   DayPlannerTimelineView.resolveRenderGroupPillOptions({
      items: [{ label }],
   });

   assert.deepEqual(calls, [['single', label]]);
});


test('Test_ResolveRenderGroupPillOptions_TestGrouped_ExpectDelegates', () => {
   const originalSingle = DayPlannerScheduledPillOptions.resolveScheduledPillOptions;
   const originalGrouped = DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions;
   const items = [{ label: AFRICAN_LION }, { label: AMUR_TIGER }];
   const calls = [];

   DayPlannerScheduledPillOptions.resolveScheduledPillOptions = () => ({ menuItems: [] });
   DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions = (...args) => {
      calls.push(['grouped', args.at(Position.FIRST).length]);
      return { menuItems: [] };
   };

   using cleanup = deferCleanup(() => {
      DayPlannerScheduledPillOptions.resolveScheduledPillOptions = originalSingle;
      DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions = originalGrouped;
   });

   DayPlannerTimelineView.resolveRenderGroupPillOptions({ items });

   assert.deepEqual(calls, [['grouped', items.length]]);
});


test('Test_TimelineSlotRowHeightFraction_TestSpan_ExpectScaled', () => {
   const slotSpanMinutes = TimelineLayoutConstants.TIMELINE_SLOT_MINUTES * 2;

   const fraction = DayPlannerTimelineView.timelineSlotRowHeightFraction(slotSpanMinutes);

   assert.equal(fraction, slotSpanMinutes / TimelineLayoutConstants.TIMELINE_SLOT_MINUTES);
});


test('Test_TimelineSlotRowHeightFraction_TestNaN_ExpectOne', () => {
   const fraction = DayPlannerTimelineView.timelineSlotRowHeightFraction(Number.NaN);

   assert.equal(fraction, 1);
});


test('Test_MakeTimelineRow_TestSpan_ExpectCssVars', () => {
   const label = ZooClockTimeHelper.formatClockTime(ZooClockTimeHelper.timeKeyString(9, 30));
   const slotSpanMinutes = 45;

   const [timeCell, gridLine] = DayPlannerTimelineView.makeTimelineRow(label, slotSpanMinutes);

   assert.equal(timeCell.className, 'itinerary-day-time');
   assert.equal(gridLine.className, 'itinerary-day-grid-line');
   assert.equal(
      timeCell.style['--itinerary-slot-row-height-fraction']
         ?? timeCell.attributes?.['style:--itinerary-slot-row-height-fraction'],
      String(slotSpanMinutes / TimelineLayoutConstants.TIMELINE_SLOT_MINUTES)
   );
});


test('Test_AppendTimelineBoundaryLabel_TestEmpty_ExpectNoLabel', () => {
   const timeCell = document.createElement('div');

   DayPlannerTimelineView.appendTimelineBoundaryLabel(timeCell, '');

   assert.equal(timeCell.children.length, 0);
});


test('Test_AppendTimelineBoundaryLabel_TestLabel_ExpectNode', () => {
   const timeCell = document.createElement('div');
   const label = 'Open';

   DayPlannerTimelineView.appendTimelineBoundaryLabel(timeCell, label);

   assert.equal(
      timeCell.querySelector('.itinerary-day-time-boundary-label')?.textContent,
      label
   );
});


test('Test_MakeUnavailableMessage_TestText_ExpectNode', () => {
   const text = 'Hours unavailable';

   const message = DayPlannerTimelineView.makeUnavailableMessage(text);

   assert.equal(message.className, 'itinerary-day-unavailable');
   assert.equal(message.textContent, text);
});


test('Test_AppendScheduledItems_TestEventBlockAndPill_ExpectAppends', () => {
   const originalUses = DayPlannerTimelineView.usesScheduledTimelineEventBlock;
   const originalMake = DayPlannerTimelineView.makeScheduledItemBlock;
   const originalOptions = DayPlannerScheduledPillOptions.resolveScheduledPillOptions;
   const originalAppend = DayPlannerTimelinePillAppender.appendScheduledDurationPill;
   const talkLabel = 'Wildlife Talk';
   const blocks = [];
   const pills = [];

   DayPlannerTimelineView.usesScheduledTimelineEventBlock = (item) => item.useBlock;
   DayPlannerTimelineView.makeScheduledItemBlock = (...args) => {
      blocks.push(args.at(Position.FIRST));
      const el = document.createElement('div');
      el.className = 'block';
      return el;
   };
   DayPlannerScheduledPillOptions.resolveScheduledPillOptions = () => ({ menuItems: [] });
   DayPlannerTimelinePillAppender.appendScheduledDurationPill = (_grid, options) => {
      pills.push(options.label);
   };

   using cleanup = deferCleanup(() => {
      DayPlannerTimelineView.usesScheduledTimelineEventBlock = originalUses;
      DayPlannerTimelineView.makeScheduledItemBlock = originalMake;
      DayPlannerScheduledPillOptions.resolveScheduledPillOptions = originalOptions;
      DayPlannerTimelinePillAppender.appendScheduledDurationPill = originalAppend;
   });

   const gridLine = document.createElement('div');
   DayPlannerTimelineView.appendScheduledItems(gridLine, [
      {
         items: [{
            useBlock: true,
            row: document.createElement('div'),
            maximumDuration: TimelineLayoutConstants.TIMELINE_SLOT_MINUTES,
            offsetFraction: 0,
            item: { species: AFRICAN_LION },
         }],
      },
      {
         label: talkLabel,
         durationMinutes: TimelineLayoutConstants.TIMELINE_SLOT_MINUTES,
         items: [{
            useBlock: false,
            label: talkLabel,
            item: { start_time: ZooClockTimeHelper.timeKeyString(11, 0), end_time: ZooClockTimeHelper.timeKeyString(11, 30) },
         }],
      },
   ]);

   assert.equal(blocks.length, 1);
   assert.deepEqual(pills, [talkLabel]);
   assert.ok(gridLine.querySelector('.block'));
});


test('Test_AppendScheduledItems_TestTalkLocation_ExpectAustralasiaColor', () => {
   const { gridLine } = _makeTimelineGridLine();
   const row = _makeEventCardRow();
   const item = {
      name: 'Komodo Dragon',
      location: TestPlaces.exhibits.AUSTRALASIA_PAVILION,
   };

   DayPlannerTimelineView.appendScheduledItems(gridLine, [{
      items: [{
         row,
         maximumDuration: 30,
         offsetFraction: 0,
         scheduleItemKind: ScheduleItemKind.GUARDIANS_TALK.itemType,
         item,
      }],
   }]);

   const card = gridLine.querySelector('.itinerary-day-event-card');
   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.ok(card);
   assert.ok(card.classList.contains('itinerary-day-scheduled-pill--region-colored'));
   assert.ok(card.classList.contains(`itinerary-day-scheduled-pill--region-${slug}`));
   assert.equal(card.getAttribute('data-region-slug'), slug);
});


test('Test_AppendScheduledItems_TestAttractionRegion_ExpectFrontCourtyardColor', () => {
   const { gridLine } = _makeTimelineGridLine();
   const row = _makeEventCardRow();
   const item = {
      name: 'Zoomobile',
      region: 'Front Courtyard',
   };

   DayPlannerTimelineView.appendScheduledItems(gridLine, [{
      items: [{
         row,
         maximumDuration: 15,
         offsetFraction: 0,
         scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
         item,
      }],
   }]);

   const card = gridLine.querySelector('.itinerary-day-event-card');
   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.ok(card);
   assert.ok(card.classList.contains(`itinerary-day-scheduled-pill--region-${slug}`));
   assert.equal(card.getAttribute('data-region-slug'), slug);
});


test('Test_AppendScheduledItems_TestWildEncounterRegion_ExpectAmericasColor', () => {
   const { gridLine } = _makeTimelineGridLine();
   const row = _makeEventCardRow();
   const item = {
      name: 'Capybara',
      meeting_spot: 'Wild Encounter - Mayan Temple Meeting Spot',
      region: 'Americas',
   };

   DayPlannerTimelineView.appendScheduledItems(gridLine, [{
      items: [{
         row,
         maximumDuration: 30,
         offsetFraction: 0,
         scheduleItemKind: ScheduleItemKind.WILD_ENCOUNTER.itemType,
         item,
      }],
   }]);

   const card = gridLine.querySelector('.itinerary-day-event-card');
   const slug = RegionColors.resolveRegionColorSlugForScheduledItem(item);

   assert.ok(card);
   assert.ok(card.classList.contains(`itinerary-day-scheduled-pill--region-${slug}`));
   assert.equal(card.getAttribute('data-region-slug'), slug);
});
