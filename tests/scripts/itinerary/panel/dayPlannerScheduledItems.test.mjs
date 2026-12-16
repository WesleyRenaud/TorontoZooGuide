import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { DayPlannerScheduledItems } from '../../../../scripts/itinerary/panel/dayPlannerScheduledItems.js';
import { DayPlannerScheduledPillOptions } from '../../../../scripts/itinerary/panel/components/dayPlannerScheduledPillOptions.js';
import { GuardiansTalkScheduleItemKey } from '../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { allTextFor } from '../../helpers/panelRowsTestSetup.mjs';
import { Strings } from '../../../../scripts/strings.js';
import { makeScheduledItem } from '../../helpers/scheduledPillTestSetup.mjs';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { TransportationScheduleItemKey } from '../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_LION_AFRICA_SAVANNA = 'African Lion||Africa Savanna';
const AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN;
const AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION;
const CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN;
const CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION;
const EURASIA_ZOOMOBILE_STATION = TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION;
const MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION;
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;
const TIME_10_34_AM = ZooClockTimeHelper.displayString(10, 34);
const TIME_10_49_AM = ZooClockTimeHelper.displayString(10, 49);
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);
const TIME_11_04_AM = ZooClockTimeHelper.displayString(11, 4);
const TIME_11_19_AM = ZooClockTimeHelper.displayString(11, 19);
const TIME_11_30_AM = ZooClockTimeHelper.displayString(11, 30);
const TIME_12_15_PM = ZooClockTimeHelper.displayString(12, 15);
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);
const TIME_2_30_PM = ZooClockTimeHelper.displayString(14, 30);
const TIME_2_40_PM = ZooClockTimeHelper.displayString(14, 40);
const TIME_3_00_PM = ZooClockTimeHelper.displayString(15, 0);
const TIME_9_00_AM = ZooClockTimeHelper.displayString(9, 0);
const TIME_9_20_AM = ZooClockTimeHelper.displayString(9, 20);
const TIME_9_30_AM = ZooClockTimeHelper.displayString(9, 30);
const TUNDRA_ZOOMOBILE_STATION = TestPlaces.transportation.TUNDRA_ZOOMOBILE_STATION;
const WESTERN_LOWLAND_GORILLA = TestPlaces.animals.WESTERN_LOWLAND_GORILLA;

installDomTestHooks();

test('Test_ResolveScheduledPillOptions_TestPureTransportations_ExpectHideUnschedule', () => {
   const options = DayPlannerScheduledPillOptions.resolveScheduledPillOptions(
      {
         scheduleItemKind: ScheduleItemKind.TRANSPORTATION.itemType,
         scheduleItemKey: new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, false).toWire(),
         item: {
            name: TestPlaces.transportation.ZOOMMOBILE,
            added_as_attraction: false,
            start_time: TIME_2_30_PM,
            end_time: TIME_3_00_PM,
         },
      },
      {
         onUnscheduleItineraryItem: () => {
            throw new Error('pure transportations should not expose unschedule');
         },
         onRemoveItineraryItem: () => {},
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   assert.deepEqual(
      options.menuItems?.map((item) => item.label),
      [Strings.itinerary.dayPlanner.remove]
   );
});


test('Test_ResolveScheduledPillOptions_TestAddedAsAttraction_ExpectKeepUnschedule', () => {
   const options = DayPlannerScheduledPillOptions.resolveScheduledPillOptions(
      {
         scheduleItemKind: ScheduleItemKind.TRANSPORTATION.itemType,
         scheduleItemKey: new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, true).toWire(),
         item: {
            name: TestPlaces.transportation.ZOOMMOBILE,
            added_as_attraction: true,
            start_time: TIME_2_30_PM,
            end_time: TIME_3_00_PM,
         },
      },
      {
         onUnscheduleItineraryItem: () => {},
         onRemoveItineraryItem: () => {},
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   assert.deepEqual(
      options.menuItems?.map((item) => item.label),
      [Strings.itinerary.dayPlanner.unschedule, Strings.itinerary.dayPlanner.remove]
   );
});


test('Test_ResolveGroupedScheduledPillOptions_TestGroupedPills_ExpectMergedMenus', () => {
   const options = DayPlannerScheduledPillOptions.resolveGroupedScheduledPillOptions(
      [
         makeScheduledItem(AFRICAN_LION, 570),
         makeScheduledItem(TestPlaces.animals.CHEETAH, 570),
      ],
      {
         onUnscheduleItineraryItem: () => {},
         onRemoveItineraryItem: () => {},
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   assert.equal(options.menuItems?.length, 4);
});


test('Test_BuildScheduledItemRowsContext_TestGenericEvents_ExpectOnTimeline', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         events: [
            {
               event_type: 'lunch',
               start_time: ZooClockTimeHelper.displayString(12, 0),
               end_time: ZooClockTimeHelper.displayString(12, 40),
            },
         ],
      },
      [720, 750],
      1140
   );
   const lunchItems = [...context.itemsByStart.values()].flat();

   assert.equal(lunchItems.length, 1);
   assert.equal(lunchItems[Position.FIRST].label, 'Lunch');
   assert.equal(lunchItems[Position.FIRST].scheduleItemKind, ScheduleItemKind.EVENT.kind);
   assert.equal(lunchItems[Position.FIRST].scheduleItemEventType, 'lunch');
   assert.equal(lunchItems[Position.FIRST].maximumDuration, 40);
   assert.equal(lunchItems[Position.FIRST].anchorSlotMinutes, 720);
});


test('Test_ResolveScheduledPillOptions_TestGenericEvents_ExpectOnlyRemove', () => {
   const removeRequests = [];

   const options = DayPlannerScheduledPillOptions.resolveScheduledPillOptions(
      {
         scheduleItemKind: ScheduleItemKind.EVENT.kind,
         scheduleItemEventType: 'lunch',
         scheduleItemKey: '',
      },
      {
         onUnscheduleItineraryItem: () => {
            throw new Error('generic events should not expose unschedule');
         },
         onRemoveItineraryItem: (request) => {
            removeRequests.push(request);
         },
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   assert.equal(options.menuItems?.length, 1);
   assert.equal(options.menuItems?.[Position.FIRST]?.label, Strings.itinerary.dayPlanner.remove);

   options.menuItems?.[Position.FIRST]?.onAction?.();

   assert.deepEqual(removeRequests, [{
      itemType: 'lunch',
      key: '',
   }]);
});


test('Test_ResolveScheduledPillOptions_TestAnimalsAndTalks_ExpectRemove', () => {
   const removeRequests = [];

   const animalOptions = DayPlannerScheduledPillOptions.resolveScheduledPillOptions(
      {
         scheduleItemKind: 'animals',
         scheduleItemKey: AFRICAN_LION_AFRICA_SAVANNA,
      },
      {
         onRemoveItineraryItem: (request) => {
            removeRequests.push(request);
         },
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   animalOptions.menuItems?.find((item) => item.label === Strings.itinerary.dayPlanner.remove)?.onAction?.();

   assert.deepEqual(removeRequests, [{
      itemType: 'animals',
      key: AFRICAN_LION_AFRICA_SAVANNA,
   }]);

   const amurTigerTalkKey = new GuardiansTalkScheduleItemKey(
      TestPlaces.animals.AMUR_TIGER,
      ZooClockTimeHelper.displayString(13, 30),
      TIME_2_00_PM
   ).toWire();
   const talkOptions = DayPlannerScheduledPillOptions.resolveScheduledPillOptions(
      {
         scheduleItemKind: 'guardians_talks',
         scheduleItemKey: amurTigerTalkKey,
      },
      {
         onRemoveItineraryItem: (request) => {
            removeRequests.push(request);
         },
      },
      { scheduledItemMenuAria: 'Menu', unschedule: Strings.itinerary.dayPlanner.unschedule, remove: Strings.itinerary.dayPlanner.remove }
   );

   assert.equal(talkOptions.menuItems?.length, 1);
   assert.equal(talkOptions.menuItems?.[Position.FIRST]?.label, Strings.itinerary.dayPlanner.remove);

   talkOptions.menuItems?.[Position.FIRST]?.onAction?.();

   assert.deepEqual(removeRequests[Position.SECOND], {
      itemType: 'guardians_talks',
      key: amurTigerTalkKey,
   });
});


test('Test_BuildScheduledItemRowsContext_TestSeparateViewingSpots_ExpectDistinct', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [
            {
               species: WESTERN_LOWLAND_GORILLA,
               exhibit: AFRICAN_RAINFOREST_PAVILION,
               enclosure_name: TestPlaces.enclosures.INDOOR,
               start_time: TIME_9_30_AM,
               end_time: ZooClockTimeHelper.displayString(9, 35),
            },
            {
               species: WESTERN_LOWLAND_GORILLA,
               exhibit: AFRICAN_RAINFOREST_PAVILION,
               enclosure_name: TestPlaces.enclosures.OUTDOOR,
               start_time: ZooClockTimeHelper.displayString(9, 40),
               end_time: ZooClockTimeHelper.displayString(9, 45),
            },
         ],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         events: [],
      },
      [570, 600],
      1140
   );
   const animalItems = [...context.itemsByStart.values()].flat()
      .filter((item) => item.scheduleItemKind === ScheduleItemKind.ANIMAL.itemType);

   assert.equal(animalItems.length, 2);
   assert.deepEqual(
      animalItems.map((item) => item.scheduleItemKey).sort(),
      [
         'Western Lowland Gorilla||African Rainforest Pavilion||Indoor',
         'Western Lowland Gorilla||African Rainforest Pavilion||Outdoor',
      ]
   );
   assert.equal(context.scheduledAnimalIndexes.size, 2);
});


test('Test_BuildScheduledItemRowsContext_TestCoveredByTalk_ExpectOmitPillKeepScheduled', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [
            {
               species: AFRICAN_LION,
               exhibit: AFRICA_SAVANNA,
               enclosure_name: null,
               start_time: TIME_11_00_AM,
               end_time: TIME_11_30_AM,
               covered_by_talk: true,
            },
            {
               species: TestPlaces.animals.CHEETAH,
               exhibit: AFRICA_SAVANNA,
               enclosure_name: null,
               start_time: ZooClockTimeHelper.displayString(11, 40),
               end_time: ZooClockTimeHelper.displayString(11, 45),
               covered_by_talk: false,
            },
         ],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         events: [],
      },
      [660, 690, 720],
      1140
   );
   const animalItems = [...context.itemsByStart.values()].flat()
      .filter((item) => item.scheduleItemKind === ScheduleItemKind.ANIMAL.itemType);

   assert.equal(animalItems.length, 1);
   assert.equal(animalItems[Position.FIRST].item.species, TestPlaces.animals.CHEETAH);
   assert.equal(context.scheduledAnimalIndexes.size, 2);
});


test('Test_BuildScheduledItinerary_TestMissingCollections_ExpectEmpty', () => {

   assert.deepEqual(DayPlannerScheduledItems.buildScheduledItinerary({}), {
      animals: [],
      attractions: [],
      transportations: [],
      guardiansTalks: [],
      wildEncounters: [],
   });
});


test('Test_BuildScheduledItemRowsContext_TestStationRange_ExpectRendered', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         transportations: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               added_as_attraction: false,
               bulk_transit_evaluated: true,
               start_time: TIME_2_30_PM,
               end_time: TIME_3_00_PM,
               legs: [
                  {
                     from_station: 'Main Station',
                     to_station: CANADIAN_DOMAIN,
                     start_time: TIME_2_30_PM,
                     end_time: TIME_2_40_PM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN,
                     to_station: 'Wildlife Health',
                     start_time: TIME_2_40_PM,
                     end_time: TIME_3_00_PM,
                  },
               ],
            },
         ],
         events: [],
      },
      [870, 900],
      1140
   );
   const transportationItems = [...context.itemsByStart.values()].flat()
      .filter((item) => (
         item.scheduleItemKind === ScheduleItemKind.TRANSPORTATION.itemType
      ));

   assert.equal(transportationItems.length, 1);
   assert.equal(transportationItems[Position.FIRST].label, TestPlaces.transportation.ZOOMMOBILE);
   assert.equal(transportationItems[Position.FIRST].scheduleItemKey, new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, false).toWire());
   assert.equal(context.scheduledTransportationIndexes.size, 1);
   assert.match(
      allTextFor(transportationItems[Position.FIRST].row),
      /Main Station → Wildlife Health/
   );
});


test('Test_BuildScheduledItemRowsContext_TestDiscontinuousRides_ExpectSplitPills', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [],
         transportations: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               added_as_attraction: false,
               bulk_transit_evaluated: true,
               start_time: TIME_9_00_AM,
               end_time: TIME_11_19_AM,
               legs: [
                  {
                     from_station: MAIN_ZOOMOBILE_STATION,
                     to_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
                     start_time: TIME_9_00_AM,
                     end_time: TIME_9_20_AM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
                     to_station: AFRICA_ZOOMOBILE_STATION,
                     start_time: TIME_9_20_AM,
                     end_time: TIME_9_30_AM,
                  },
                  {
                     from_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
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
                     to_station: MAIN_ZOOMOBILE_STATION,
                     start_time: TIME_11_04_AM,
                     end_time: TIME_11_19_AM,
                  },
               ],
            },
         ],
         events: [],
      },
      [540, 570, 600, 630, 660, 690],
      1140
   );
   const transportationItems = [...context.itemsByStart.values()].flat()
      .filter((item) => (
         item.scheduleItemKind === ScheduleItemKind.TRANSPORTATION.itemType
      ))
      .sort((left, right) => left.startMinutes - right.startMinutes);

   assert.equal(transportationItems.length, 2);
   assert.equal(transportationItems[Position.FIRST].startMinutes, 540);
   assert.equal(transportationItems[Position.FIRST].maximumDuration, 30);
   assert.equal(transportationItems[Position.SECOND].startMinutes, 624);
   assert.equal(transportationItems[Position.SECOND].maximumDuration, 55);
   assert.match(
      allTextFor(transportationItems[Position.FIRST].row),
      /Main Zoomobile Station → Africa Zoomobile Station/
   );
   assert.match(
      allTextFor(transportationItems[Position.SECOND].row),
      /Canadian Domain Zoomobile Station → Main Zoomobile Station/
   );
});


test('Test_BuildScheduledItemRowsContext_TestTrimmedGuardiansTalk_ExpectScheduledDurationNotCatalogMaximum', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [
            {
               name: AFRICAN_PENGUIN,
               location: AFRICA_SAVANNA,
               start_time: TIME_12_15_PM,
               end_time: ZooClockTimeHelper.displayString(12, 30),
               maximum_duration: 30,
            },
         ],
         wildEncounters: [
            {
               name: MASAI_GIRAFFE,
               meeting_spot: TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT,
               start_time: TIME_11_30_AM,
               end_time: TIME_12_15_PM,
               maximum_duration: 45,
            },
         ],
         events: [],
      },
      [690, 720, 735, 750],
      1140
   );

   const items = [...context.itemsByStart.values()].flat();
   const talk = items.find((item) => item.label === AFRICAN_PENGUIN);
   const encounter = items.find((item) => item.label === MASAI_GIRAFFE);

   assert.equal(talk?.maximumDuration, 15);
   assert.equal(encounter?.maximumDuration, 45);
});


test('Test_BuildScheduledItemRowsContext_TestMissingScheduledDuration_ExpectCatalogMaximum', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [
            {
               name: AFRICAN_PENGUIN,
               location: AFRICA_SAVANNA,
               start_time: TIME_12_15_PM,
               end_time: TIME_12_15_PM,
               maximum_duration: 30,
            },
         ],
         wildEncounters: [],
         events: [],
      },
      [735, 750],
      1140
   );

   const talk = [...context.itemsByStart.values()].flat()
      .find((item) => item.label === AFRICAN_PENGUIN);

   assert.equal(talk?.maximumDuration, 30);
});


test('Test_BuildScheduledItemRowsContext_TestDeletedWildEncounters_ExpectOmitted', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [],
         wildEncounters: [
            {
               name: 'Kangaroo',
               meeting_spot: TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
               start_time: ZooClockTimeHelper.displayString(15, 30),
               end_time: ZooClockTimeHelper.displayString(16, 15),
               maximum_duration: 45,
               is_deleted: true,
            },
         ],
         events: [],
      },
      [870, 900],
      1140
   );

   assert.equal([...context.itemsByStart.values()].flat().length, 0);
   assert.equal(context.scheduledWildEncounterIndexes.size, 0);
});


test('Test_BuildScheduledItemRowsContext_TestDeletedGuardiansTalks_ExpectOmitted', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [],
         attractions: [],
         guardiansTalks: [
            {
               name: 'North American River Otter',
               location: TestPlaces.exhibits.AMERICAS_PAVILION,
               start_time: TIME_2_00_PM,
               end_time: ZooClockTimeHelper.displayString(14, 15),
               maximum_duration: 15,
               is_deleted: true,
            },
         ],
         wildEncounters: [],
         events: [],
      },
      [840, 870],
      1140
   );

   assert.equal([...context.itemsByStart.values()].flat().length, 0);
   assert.equal(context.scheduledGuardiansTalkIndexes.size, 0);
});


test('Test_BuildScheduledItemRowsContext_TestTalksAttractionsAndFilters_ExpectRows', () => {
   const context = DayPlannerScheduledItems.buildScheduledItemRowsContext(
      {
         animals: [
            { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA },
         ],
         attractions: [
            {
               name: TestPlaces.attractions.CONSERVATION_CAROUSEL,
               start_time: TIME_11_00_AM,
               end_time: ZooClockTimeHelper.displayString(11, 20),
            },
         ],
         guardiansTalks: [
            {
               name: AFRICAN_LION,
               location: AFRICA_SAVANNA,
               start_time: ZooClockTimeHelper.displayString(13, 0),
               end_time: ZooClockTimeHelper.displayString(13, 15),
               maximum_duration: 15,
            },
         ],
         wildEncounters: [
            {
               name: 'Kangaroo',
               meeting_spot: 'Eurasia',
               start_time: TIME_3_00_PM,
               end_time: ZooClockTimeHelper.displayString(15, 45),
               maximum_duration: 45,
            },
         ],
         transportations: [
            {
               name: TestPlaces.transportation.ZOOMMOBILE,
               added_as_attraction: true,
            },
         ],
         events: [],
      },
      [660, 780, 900],
      1140
   );

   const items = [...context.itemsByStart.values()].flat();

   assert.ok(items.some((item) => item.scheduleItemKind === 'guardians_talks'));
   assert.ok(items.some((item) => item.scheduleItemKind === 'wild_encounters'));
   assert.ok(items.some((item) => item.scheduleItemKind === ScheduleItemKind.ATTRACTION.itemType));
   assert.equal(context.scheduledTransportationIndexes.size, 0);
   assert.equal(context.scheduledAnimalIndexes.size, 0);
});


test('Test_MergeScheduledItemsByAnchorSlot_TestNoAnchor_ExpectSkipped', () => {
   const merged = DayPlannerScheduledItems.mergeScheduledItemsByAnchorSlot(
      [{ startMinutes: 100, label: 'X' }],
      [],
      200
   );

   assert.equal(merged.size, 0);
});


test('Test_BuildScheduledAndUnscheduledItinerary_TestIndexes_ExpectFiltered', () => {
   const itinerary = {
      animals: [{ species: 'A' }, { species: 'B' }],
      attractions: [{ name: 'C' }, { name: 'D' }],
      transportations: [{ name: 'E' }, { name: 'F' }],
      guardiansTalks: [{ name: 'G' }, { name: 'H' }],
      wildEncounters: [{ name: 'I' }, { name: 'J' }],
   };
   const indexes = {
      scheduledAnimalIndexes: new Set([Position.FIRST]),
      scheduledAttractionIndexes: new Set([Position.SECOND]),
      scheduledTransportationIndexes: new Set([Position.FIRST]),
      scheduledGuardiansTalkIndexes: new Set([Position.SECOND]),
      scheduledWildEncounterIndexes: new Set([Position.FIRST]),
   };

   assert.deepEqual(DayPlannerScheduledItems.buildScheduledItinerary(itinerary, indexes), {
      animals: [{ species: 'A' }],
      attractions: [{ name: 'D' }],
      transportations: [{ name: 'E' }],
      guardiansTalks: [{ name: 'H' }],
      wildEncounters: [{ name: 'I' }],
   });
   assert.deepEqual(DayPlannerScheduledItems.buildUnscheduledItinerary(itinerary, indexes), {
      ...itinerary,
      animals: [{ species: 'B' }],
      attractions: [{ name: 'C' }],
      transportations: [{ name: 'F' }],
      guardiansTalks: [{ name: 'G' }],
      wildEncounters: [{ name: 'J' }],
   });
});


test('Test_BuildUnscheduledItinerary_TestTransportationOnlyAnimals_ExpectOmitted', () => {

   assert.deepEqual(DayPlannerScheduledItems.buildUnscheduledItinerary({
      animals: [
         { species: AFRICAN_LION },
         { species: MASAI_GIRAFFE, added_by_transportation: true },
      ],
   }).animals, [{ species: AFRICAN_LION }]);
});
