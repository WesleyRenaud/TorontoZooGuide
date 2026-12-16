import test from 'node:test';
import assert from 'node:assert/strict';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ScheduleItemSearcher } from '../../../../scripts/itinerary/panel/scheduleItemSearcher.js';
import { ScheduleItemTypes } from '../../../../scripts/itinerary/panel/scheduleItemTypes.js';
import { ItineraryEventTypes } from '../../../../scripts/itinerary/itineraryEventTypes.js';
import { GuardiansTalkScheduleItemKey } from '../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkScheduleItemKey.js';
import { WildEncounterScheduleItemKey } from '../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { Strings } from '../../../../scripts/strings.js';
import { TransportationScheduleItemKey } from '../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';
import {
   ScheduleItemKeySeparator,
} from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';

const AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const GIANT_PANDA = 'Giant Panda';
const KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO;
const POLAR_BEAR = 'Polar Bear';
const TIGER_TALK = 'Tiger Talk';
const TIME_14_00 = ZooClockTimeHelper.timeKeyString(14, 0);
const TIME_1_00_PM = ZooClockTimeHelper.displayString(13, 0);
const TIME_1_30_PM = ZooClockTimeHelper.displayString(13, 30);
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);
const ZOO_SHUTTLE = 'Zoo Shuttle';

test('Test_BuildScheduleItemSearchPayload_TestAnimalModule_ExpectAnimalsOnly', () => {
   const query = 'panda';
   const itemType = ScheduleItemKind.ANIMAL.itemType;

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, {
      query,
      includeAnimals: true,
      includeOffDisplayAnimals: true,
      forItinerary: true,
   });
});


test('Test_BuildScheduleItemSearchPayload_TestAttractionModule_ExpectAttractionsOnly', () => {
   const query = 'ride';
   const itemType = ScheduleItemKind.ATTRACTION.itemType;

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, {
      query,
      includeAttractions: true,
      includeClosedAttractions: true,
   });
});


test('Test_BuildScheduleItemSearchPayload_TestTransportationModule_ExpectTransportationsOnly', () => {
   const query = 'zoomobile';
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, {
      query,
      includeTransportations: true,
   });
});


test('Test_BuildScheduleItemSearchPayload_TestWildEncounterModule_ExpectWildEncountersOnly', () => {
   const query = 'rainforest';
   const itemType = ScheduleItemKind.WILD_ENCOUNTER.itemType;

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, {
      query,
      includeWildEncounters: true,
   });
});


test('Test_BuildScheduleItemSearchPayload_TestGuardiansTalkModule_ExpectGuardiansTalksOnly', () => {
   const query = 'tiger';
   const itemType = ScheduleItemKind.GUARDIANS_TALK.itemType;

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, {
      query,
      includeGuardiansTalks: true,
   });
});


test('Test_BuildSchedulableEventTypes_TestArrivalDeparture_ExpectOmitted', () => {
   const lunch = 'lunch';
   const breakType = 'break';
   const itineraryConfig = {
      eventTypes: ['arrival', lunch, 'departure', breakType],
      visitBoundaryEventTypes: {
         arrival: 'arrival',
         departure: 'departure',
      },
   };

   const eventTypes = ItineraryEventTypes.buildSchedulableEventTypes(itineraryConfig);

   assert.deepEqual(eventTypes, [lunch, breakType]);
});


test('Test_BuildSchedulableEventTypes_TestNullConfig_ExpectEmpty', () => {
   const eventTypes = ItineraryEventTypes.buildSchedulableEventTypes(null);

   assert.deepEqual(eventTypes, []);
});


test('Test_BuildScheduleItemSearchPayload_TestEventTypeSelection_ExpectQueryOnly', () => {
   const itemType = 'lunch';
   const query = 'snack';

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload(itemType, query);

   assert.deepEqual(payload, { query });
});


test('Test_ExtractScheduleItemSearchRows_TestEventTypeSelection_ExpectEmptyRows', () => {
   const itemType = 'lunch';
   const response = {
      animals: [{ species: AMUR_TIGER, exhibit: EURASIA_WILDS }],
      attractions: [{ name: CONSERVATION_CAROUSEL }],
   };

   const rows = ScheduleItemSearcher.extractScheduleItemSearchRows(itemType, response);

   assert.deepEqual(rows, []);
});


test('Test_BuildScheduleItemSearchPayload_TestUnsetModule_ExpectCombinedIncludes', () => {
   const query = 'tiger';

   const payload = ScheduleItemSearcher.buildScheduleItemSearchPayload('', query);

   assert.deepEqual(payload, {
      query,
      includeAnimals: true,
      includeOffDisplayAnimals: true,
      includeAttractions: true,
      includeClosedAttractions: true,
      includeGuardiansTalks: true,
      includeWildEncounters: true,
      forItinerary: true,
   });
});


test('Test_ScheduleItemTypes_TestTypeDropdownOrder_ExpectPlaceholderFirst', () => {
   const typePlaceholder = 'Choose what to schedule';
   const breakfast = 'breakfast';
   const lunch = 'lunch';

   const options = ScheduleItemTypes.buildScheduleItemTypeOptions(
      [breakfast, lunch],
      { typePlaceholder }
   );

   assert.deepEqual(options, [
      { value: '', label: typePlaceholder, selected: true },
      { value: breakfast, label: 'Breakfast' },
      { value: lunch, label: 'Lunch' },
      { value: ScheduleItemKind.ANIMAL.itemType, label: Strings.entityLabels.animal },
      { value: ScheduleItemKind.ATTRACTION.itemType, label: Strings.entityLabels.attraction },
      {
         value: ScheduleItemKind.GUARDIANS_TALK.itemType,
         label: Strings.entityLabels.guardiansTalk,
      },
      {
         value: ScheduleItemKind.WILD_ENCOUNTER.itemType,
         label: Strings.entityLabels.wildEncounter,
      },
      {
         value: ScheduleItemKind.TRANSPORTATION.itemType,
         label: Strings.entityLabels.transportation,
      },
   ]);
});


test('Test_IsScheduleItemTypeUnset_TestEmpty_ExpectTrue', () => {
   const unset = ScheduleItemTypes.isScheduleItemTypeUnset('');

   assert.equal(unset, true);
});


test('Test_IsScheduleItemSearchEnabled_TestUnsetWithEventTypes_ExpectTrue', () => {
   const eventTypes = ['lunch', 'break'];

   const enabled = ScheduleItemTypes.isScheduleItemSearchEnabled('', eventTypes);

   assert.equal(enabled, true);
});


test('Test_IsScheduleItemEventType_TestUnset_ExpectFalse', () => {
   const eventTypes = ['lunch', 'break'];

   const isEvent = ItineraryEventTypes.isScheduleItemEventType('', eventTypes);

   assert.equal(isEvent, false);
});


test('Test_IsScheduleItemSearchEnabled_TestLunch_ExpectFalse', () => {
   const eventType = 'lunch';
   const eventTypes = [eventType, 'break'];

   const enabled = ScheduleItemTypes.isScheduleItemSearchEnabled(eventType, eventTypes);

   assert.equal(enabled, false);
});


test('Test_IsScheduleItemEventType_TestLunch_ExpectTrue', () => {
   const eventType = 'lunch';
   const eventTypes = [eventType, 'break'];

   const isEvent = ItineraryEventTypes.isScheduleItemEventType(eventType, eventTypes);

   assert.equal(isEvent, true);
});


test('Test_IsScheduleItemSearchEnabled_TestCatalogTypes_ExpectTrue', () => {
   const eventTypes = ['lunch', 'break'];
   const catalogTypes = [
      ScheduleItemKind.ANIMAL.itemType,
      ScheduleItemKind.ATTRACTION.itemType,
      ScheduleItemKind.TRANSPORTATION.itemType,
      ScheduleItemKind.GUARDIANS_TALK.itemType,
      ScheduleItemKind.WILD_ENCOUNTER.itemType,
   ];

   const enabled = catalogTypes.map((itemType) => (
      ScheduleItemTypes.isScheduleItemSearchEnabled(itemType, eventTypes)
   ));

   assert.deepEqual(enabled, catalogTypes.map(() => true));
});


test('Test_ExtractScheduleItemSearchRows_TestUnsetModule_ExpectCombinedTaggedRows', () => {
   const species = GIANT_PANDA;
   const exhibit = 'Bamboo';
   const attractionName = CONSERVATION_CAROUSEL;
   const talkName = AMUR_TIGER;
   const talkLocation = EURASIA_WILDS;
   const encounterName = AFRICAN_RAINFOREST;
   const meetingSpot = 'Africa';
   const response = {
      animals: [{ species, exhibit }],
      attractions: [{ name: attractionName }],
      guardians_talks: [{ name: talkName, location: talkLocation }],
      wild_encounters: [{ name: encounterName, meeting_spot: meetingSpot }],
   };

   const rows = ScheduleItemSearcher.extractScheduleItemSearchRows('', response);

   assert.deepEqual(rows, [
      {
         species,
         exhibit,
         scheduleItemKind: ScheduleItemKind.ANIMAL.itemType,
      },
      {
         name: attractionName,
         scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
      },
      {
         name: talkName,
         location: talkLocation,
         scheduleItemKind: ScheduleItemKind.GUARDIANS_TALK.itemType,
      },
      {
         name: encounterName,
         meeting_spot: meetingSpot,
         scheduleItemKind: ScheduleItemKind.WILD_ENCOUNTER.itemType,
      },
   ]);
});


test('Test_ExtractScheduleItemSearchRows_TestAnimalModule_ExpectTaggedAnimals', () => {
   const species = GIANT_PANDA;
   const exhibit = 'Bamboo';
   const response = {
      animals: [{ species, exhibit }],
      attractions: [{ name: CONSERVATION_CAROUSEL }],
   };

   const rows = ScheduleItemSearcher.extractScheduleItemSearchRows(
      ScheduleItemKind.ANIMAL.itemType,
      response
   );

   assert.deepEqual(rows, [{
      species,
      exhibit,
      scheduleItemKind: ScheduleItemKind.ANIMAL.itemType,
   }]);
});


test('Test_ExtractScheduleItemSearchRows_TestAttractionModule_ExpectTaggedAttractions', () => {
   const attractionName = CONSERVATION_CAROUSEL;
   const response = {
      animals: [{ species: GIANT_PANDA, exhibit: 'Bamboo' }],
      attractions: [{ name: attractionName }],
   };

   const rows = ScheduleItemSearcher.extractScheduleItemSearchRows(
      ScheduleItemKind.ATTRACTION.itemType,
      response
   );

   assert.deepEqual(rows, [{
      name: attractionName,
      scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
   }]);
});


test('Test_ExtractScheduleItemSearchRows_TestTransportationModule_ExpectTagged', () => {
   const transportationName = TestPlaces.transportation.ZOOMMOBILE;
   const attractionName = CONSERVATION_CAROUSEL;
   const response = {
      transportations: [
         { name: transportationName, free_with_admission: false },
      ],
      attractions: [
         { name: attractionName, is_also_transportation: false },
         { name: transportationName, is_also_transportation: true },
      ],
   };

   const transportationRows = ScheduleItemSearcher.extractScheduleItemSearchRows(
      ScheduleItemKind.TRANSPORTATION.itemType,
      response
   );

   assert.deepEqual(transportationRows, [{
      name: transportationName,
      free_with_admission: false,
      scheduleItemKind: ScheduleItemKind.TRANSPORTATION.itemType,
   }]);
});


test('Test_ExtractScheduleItemSearchRows_TestAttractionAlsoTransportation_ExpectTagged', () => {
   const transportationName = TestPlaces.transportation.ZOOMMOBILE;
   const attractionName = CONSERVATION_CAROUSEL;
   const response = {
      transportations: [
         { name: transportationName, free_with_admission: false },
      ],
      attractions: [
         { name: attractionName, is_also_transportation: false },
         { name: transportationName, is_also_transportation: true },
      ],
   };

   const attractionRows = ScheduleItemSearcher.extractScheduleItemSearchRows(
      ScheduleItemKind.ATTRACTION.itemType,
      response
   );

   assert.deepEqual(attractionRows, [
      {
         name: attractionName,
         is_also_transportation: false,
         scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
      },
      {
         name: transportationName,
         is_also_transportation: true,
         scheduleItemKind: ScheduleItemKind.ATTRACTION.itemType,
      },
   ]);
});


test('Test_GetScheduleItemRowKindAndId_TestMixedRows_ExpectResolved', () => {
   const animalRow = {
      species: 'Tiger',
      exhibit: 'Savanna',
      scheduleItemKind: 'animals',
   };
   const attractionRow = {
      name: 'Carousel',
      scheduleItemKind: 'attractions',
   };
   const transportationRow = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: false,
      scheduleItemKind: 'transportations',
   };
   const guardiansTalkRow = {
      name: AMUR_TIGER,
      start_time: TIME_14_00,
      scheduleItemKind: 'guardians_talks',
   };
   const wildEncounterRow = {
      name: AFRICAN_RAINFOREST,
      start_time: TIME_14_00,
      scheduleItemKind: 'wild_encounters',
   };

   assert.equal(ScheduleItemSearcher.getScheduleItemRowKind(animalRow), 'animals');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowKind(attractionRow), 'attractions');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowKind(transportationRow), 'transportations');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowKind(guardiansTalkRow), 'guardians_talks');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowKind(wildEncounterRow), 'wild_encounters');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(animalRow), 'Tiger||Savanna');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(attractionRow), 'Carousel');
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(transportationRow), new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, false).toWire());
   assert.equal(
      ScheduleItemSearcher.getScheduleItemRowId(guardiansTalkRow),
      GuardiansTalkScheduleItemKey.fromRow(guardiansTalkRow).toWire()
   );
   assert.equal(
      ScheduleItemSearcher.getScheduleItemRowId(wildEncounterRow),
      WildEncounterScheduleItemKey.fromRow(wildEncounterRow).toWire()
   );
});


test('Test_ResolveEffectiveScheduleItemSelection_TestUnsetWithAnimalRow_ExpectAnimal', () => {
   const animalRow = {
      species: 'Pygmy Hippopotamus',
      exhibit: TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION,
      scheduleItemKind: 'animals',
   };

   assert.equal(
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection('', animalRow),
      ScheduleItemKind.ANIMAL.itemType
   );
   assert.equal(
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection(
         ScheduleItemKind.ATTRACTION.itemType,
         animalRow
      ),
      ScheduleItemKind.ATTRACTION.itemType
   );
});


test('Test_ResolveEffectiveScheduleItemSelection_TestUnsetWithTransportationRow_ExpectTransportation', () => {
   const transportationRow = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: false,
      scheduleItemKind: 'transportations',
   };

   assert.equal(
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection('', transportationRow),
      ScheduleItemKind.TRANSPORTATION.itemType
   );
});


test('Test_BuildItineraryScheduleItemRowIds_TestMixedItinerary_ExpectIdSets', () => {
   const ids = ScheduleItemSearcher.buildItineraryScheduleItemRowIds({
      animals: [{ species: 'Tiger', exhibit: 'Savanna' }],
      attractions: [{ name: 'Carousel' }],
      transportations: [
         { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: true },
         { name: ZOO_SHUTTLE, added_as_attraction: false },
      ],
      guardiansTalks: [{ name: AMUR_TIGER, start_time: TIME_1_30_PM }],
      wildEncounters: [
         { name: AFRICAN_RAINFOREST, start_time: '' },
         { name: 'Americas', start_time: TIME_2_00_PM },
      ],
   });

   assert.equal(ids.animalIds.has('Tiger||Savanna'), true);
   assert.equal(ids.attractionIds.has('Carousel'), true);
   assert.equal(ids.attractionIds.has(TestPlaces.transportation.ZOOMMOBILE), true);
   assert.equal(ids.attractionIds.has(ZOO_SHUTTLE), false);
   assert.equal(ids.transportationIds.has(TestPlaces.transportation.ZOOMMOBILE), false);
   assert.equal(ids.transportationIds.has(ZOO_SHUTTLE), false);
   assert.equal(ids.transportationIds.has('Zoo Shuttle||0'), true);
   assert.equal(
      ids.guardiansTalkIds.has(
         new GuardiansTalkScheduleItemKey(AMUR_TIGER, TIME_1_30_PM).toWire()
      ),
      true
   );
   assert.equal(ids.wildEncounterIds.has(AFRICAN_RAINFOREST), false);
   assert.equal(
      ids.wildEncounterIds.has(
         new WildEncounterScheduleItemKey('Americas', TIME_2_00_PM).toWire()
      ),
      true
   );
});


test('Test_BuildItineraryScheduleItemRowIds_TestUnscheduledOnly_ExpectUnscheduledIds', () => {
   const ids = ScheduleItemSearcher.buildItineraryScheduleItemRowIds({
      animals: [
         { species: 'Tiger', exhibit: 'Savanna', start_time: TIME_1_00_PM },
         { species: GIANT_PANDA, exhibit: 'Bamboo' },
      ],
      guardiansTalks: [
         { name: AMUR_TIGER, start_time: TIME_1_30_PM },
         { name: POLAR_BEAR, start_time: '' },
      ],
   }, { unscheduledOnly: true });

   assert.equal(ids.animalIds.has('Tiger||Savanna'), false);
   assert.equal(ids.animalIds.has('Giant Panda||Bamboo'), true);
   assert.equal(
      ids.guardiansTalkIds.has(
         new GuardiansTalkScheduleItemKey(AMUR_TIGER, TIME_1_30_PM).toWire()
      ),
      false
   );
   assert.equal(ids.guardiansTalkIds.has(''), true);
});


test('Test_BuildItineraryScheduleItemRowIds_TestScheduledOnly_ExpectScheduledIds', () => {
   const ids = ScheduleItemSearcher.buildItineraryScheduleItemRowIds({
      guardiansTalks: [
         { name: AMUR_TIGER, start_time: TIME_1_30_PM },
         { name: POLAR_BEAR, start_time: '' },
      ],
      wildEncounters: [
         { name: AFRICAN_RAINFOREST, start_time: TIME_2_00_PM },
      ],
   }, { scheduledOnly: true });

   assert.equal(
      ids.guardiansTalkIds.has(
         new GuardiansTalkScheduleItemKey(AMUR_TIGER, TIME_1_30_PM).toWire()
      ),
      true
   );
   assert.equal(ids.guardiansTalkIds.has(''), false);
   assert.equal(
      ids.wildEncounterIds.has(
         new WildEncounterScheduleItemKey(AFRICAN_RAINFOREST, TIME_2_00_PM).toWire()
      ),
      true
   );
});


test('Test_FilterScheduleItemRowsExcludingScheduledOccurrences_TestScheduledItems_ExpectHidden', () => {
   const rows = [
      {
         name: AMUR_TIGER,
         start_time: TIME_1_30_PM,
         scheduleItemKind: 'guardians_talks',
      },
      {
         name: POLAR_BEAR,
         start_time: TIME_2_00_PM,
         scheduleItemKind: 'guardians_talks',
      },
      {
         name: AFRICAN_RAINFOREST,
         start_time: TIME_2_00_PM,
         scheduleItemKind: 'wild_encounters',
      },
      {
         species: 'Tiger',
         exhibit: 'Savanna',
         scheduleItemKind: 'animals',
      },
      {
         species: GIANT_PANDA,
         exhibit: 'Bamboo',
         scheduleItemKind: 'animals',
      },
      {
         name: CONSERVATION_CAROUSEL,
         scheduleItemKind: 'attractions',
      },
      {
         name: KIDS_ZOO,
         scheduleItemKind: 'attractions',
      },
   ];

   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsExcludingScheduledOccurrences(rows, {
         animals: [{ species: 'Tiger', exhibit: 'Savanna', start_time: TIME_1_00_PM }],
         attractions: [{ name: CONSERVATION_CAROUSEL, start_time: ZooClockTimeHelper.displayString(11, 0) }],
         guardiansTalks: [{ name: AMUR_TIGER, start_time: TIME_1_30_PM }],
         wildEncounters: [{ name: AFRICAN_RAINFOREST, start_time: TIME_2_00_PM }],
      }),
      [
         {
            name: POLAR_BEAR,
            start_time: TIME_2_00_PM,
            scheduleItemKind: 'guardians_talks',
         },
         {
            species: GIANT_PANDA,
            exhibit: 'Bamboo',
            scheduleItemKind: 'animals',
         },
         {
            name: KIDS_ZOO,
            scheduleItemKind: 'attractions',
         },
      ]
   );
});


test('Test_FilterScheduleItemRowsForScheduleModule_TestOccurrenceRules_ExpectFiltered', () => {
   const rows = [
      {
         species: 'Tiger',
         exhibit: 'Savanna',
         scheduleItemKind: 'animals',
      },
      {
         species: GIANT_PANDA,
         exhibit: 'Bamboo',
         scheduleItemKind: 'animals',
      },
      {
         name: AMUR_TIGER,
         start_time: TIME_1_30_PM,
         scheduleItemKind: 'guardians_talks',
      },
      {
         name: AFRICAN_RAINFOREST,
         start_time: TIME_2_00_PM,
         scheduleItemKind: 'wild_encounters',
      },
   ];
   const itinerary = {
      animals: [
         { species: 'Tiger', exhibit: 'Savanna', start_time: TIME_1_00_PM },
         { species: GIANT_PANDA, exhibit: 'Bamboo' },
      ],
      guardiansTalks: [{ name: AMUR_TIGER, start_time: TIME_1_30_PM }],
      wildEncounters: [{ name: AFRICAN_RAINFOREST, start_time: TIME_2_00_PM }],
   };

   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsForScheduleModule(rows, itinerary),
      [
         {
            species: GIANT_PANDA,
            exhibit: 'Bamboo',
            scheduleItemKind: 'animals',
         },
      ]
   );
   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsForScheduleModule(rows, itinerary, {
         onlyItineraryItemsEnabled: true,
      }),
      [
         {
            species: GIANT_PANDA,
            exhibit: 'Bamboo',
            scheduleItemKind: 'animals',
         },
      ]
   );
});


test('Test_FilterScheduleItemRowsToItinerary_TestOwnedRows_ExpectKept', () => {
   const rows = [
      {
         species: 'Tiger',
         exhibit: 'Savanna',
         scheduleItemKind: 'animals',
      },
      {
         species: GIANT_PANDA,
         exhibit: 'Bamboo',
         scheduleItemKind: 'animals',
      },
      {
         name: 'Carousel',
         scheduleItemKind: 'attractions',
      },
      {
         name: 'Train',
         scheduleItemKind: 'attractions',
      },
      {
         name: AMUR_TIGER,
         start_time: TIME_1_30_PM,
         scheduleItemKind: 'guardians_talks',
      },
      {
         name: POLAR_BEAR,
         start_time: TIME_2_00_PM,
         scheduleItemKind: 'guardians_talks',
      },
      {
         name: AFRICAN_RAINFOREST,
         start_time: TIME_2_00_PM,
         scheduleItemKind: 'wild_encounters',
      },
   ];

   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsToItinerary(rows, {
         animals: [{ species: 'Tiger', exhibit: 'Savanna' }],
         attractions: [{ name: 'Carousel' }],
         guardiansTalks: [{ name: AMUR_TIGER, start_time: TIME_1_30_PM }],
         wildEncounters: [{ name: AFRICAN_RAINFOREST, start_time: TIME_2_00_PM }],
      }),
      [
         {
            species: 'Tiger',
            exhibit: 'Savanna',
            scheduleItemKind: 'animals',
         },
         {
            name: 'Carousel',
            scheduleItemKind: 'attractions',
         },
         {
            name: AMUR_TIGER,
            start_time: TIME_1_30_PM,
            scheduleItemKind: 'guardians_talks',
         },
         {
            name: AFRICAN_RAINFOREST,
            start_time: TIME_2_00_PM,
            scheduleItemKind: 'wild_encounters',
         },
      ]
   );
});


test('Test_FilterScheduleItemRowsToItinerary_TestAddedAsAttraction_ExpectAttractionId', () => {
   const zoomobileAsAttractionRow = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: true,
      scheduleItemKind: 'attractions',
   };
   const zoomobileAsTransportationRow = {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: false,
      scheduleItemKind: 'transportations',
   };
   const carouselRow = {
      name: 'Carousel',
      scheduleItemKind: 'attractions',
   };
   const attractionItinerary = {
      attractions: [],
      transportations: [
         { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: true },
      ],
   };
   const transportationItinerary = {
      attractions: [],
      transportations: [
         { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: false },
      ],
   };
   const scheduledAttractionItinerary = {
      attractions: [],
      transportations: [
         {
            name: TestPlaces.transportation.ZOOMMOBILE,
            added_as_attraction: true,
            start_time: ZooClockTimeHelper.displayString(10, 0),
         },
      ],
   };

   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsToItinerary(
         [zoomobileAsAttractionRow, zoomobileAsTransportationRow, carouselRow],
         attractionItinerary
      ),
      [zoomobileAsAttractionRow]
   );
   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsToItinerary(
         [zoomobileAsAttractionRow, zoomobileAsTransportationRow, carouselRow],
         transportationItinerary
      ),
      [zoomobileAsTransportationRow]
   );
   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsExcludingScheduledOccurrences(
         [zoomobileAsAttractionRow, zoomobileAsTransportationRow, carouselRow],
         scheduledAttractionItinerary
      ),
      [zoomobileAsTransportationRow, carouselRow]
   );
   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsForScheduleModule(
         [zoomobileAsAttractionRow, zoomobileAsTransportationRow, carouselRow],
         attractionItinerary,
         { onlyItineraryItemsEnabled: true }
      ),
      [zoomobileAsAttractionRow]
   );
});


test('Test_TagScheduleItemRow_TestModuleKinds_ExpectTagged', () => {
   const animalRow = ScheduleItemSearcher.tagScheduleItemRow(ScheduleItemKind.ANIMAL.itemType, {
      species: GIANT_PANDA,
      exhibit: EURASIA_WILDS,
   });
   const attractionRow = ScheduleItemSearcher.tagScheduleItemRow(ScheduleItemKind.ATTRACTION.itemType, {
      name: CONSERVATION_CAROUSEL,
   });
   const transportationAsAttractionRow = ScheduleItemSearcher.tagScheduleItemRow(
      ScheduleItemKind.TRANSPORTATION.itemType,
      {
         name: TestPlaces.transportation.ZOOMMOBILE,
         added_as_attraction: true,
      }
   );
   const transportationRow = ScheduleItemSearcher.tagScheduleItemRow(ScheduleItemKind.TRANSPORTATION.itemType, {
      name: TestPlaces.transportation.ZOOMMOBILE,
      added_as_attraction: false,
   });
   const guardiansTalkRow = ScheduleItemSearcher.tagScheduleItemRow(ScheduleItemKind.GUARDIANS_TALK.itemType, {
      name: AMUR_TIGER,
      start_time: TIME_1_30_PM,
   });

   assert.equal(animalRow.scheduleItemKind, ScheduleItemKind.ANIMAL.itemType);
   assert.equal(
      ScheduleItemSearcher.getScheduleItemRowId(animalRow),
      'Giant Panda||Eurasia Wilds'
   );
   assert.equal(attractionRow.scheduleItemKind, ScheduleItemKind.ATTRACTION.itemType);
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(attractionRow), CONSERVATION_CAROUSEL);
   assert.equal(
      transportationAsAttractionRow.scheduleItemKind,
      ScheduleItemKind.ATTRACTION.itemType
   );
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(transportationAsAttractionRow), TestPlaces.transportation.ZOOMMOBILE);
   assert.equal(
      transportationRow.scheduleItemKind,
      ScheduleItemKind.TRANSPORTATION.itemType
   );
   assert.equal(ScheduleItemSearcher.getScheduleItemRowId(transportationRow), new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, false).toWire());
   assert.equal(
      guardiansTalkRow.scheduleItemKind,
      ScheduleItemKind.GUARDIANS_TALK.itemType
   );
   assert.equal(
      ScheduleItemSearcher.getScheduleItemRowId(guardiansTalkRow),
      GuardiansTalkScheduleItemKey.fromRow(guardiansTalkRow).toWire()
   );
   assert.equal(ScheduleItemSearcher.tagScheduleItemRow(ScheduleItemKind.ANIMAL.itemType, null), null);
});


test('Test_ResolveEffectiveScheduleItemSelection_TestUnsetWithoutRow_ExpectSelection', () => {

   assert.equal(ScheduleItemSearcher.resolveEffectiveScheduleItemSelection('', null), '');
   assert.equal(ScheduleItemSearcher.resolveEffectiveScheduleItemSelection('', undefined), '');
});


test('Test_TagScheduleItemRow_TestWildEncounter_ExpectTagged', () => {
   const wildEncounterRow = ScheduleItemSearcher.tagScheduleItemRow(
      ScheduleItemKind.WILD_ENCOUNTER.itemType,
      { name: AFRICAN_RAINFOREST, meeting_spot: 'Africa', start_time: TIME_2_00_PM }
   );

   assert.equal(wildEncounterRow.scheduleItemKind, ScheduleItemKind.WILD_ENCOUNTER.itemType);
});


test('Test_GetItineraryItemKey_TestModuleKinds_ExpectKeys', () => {

   assert.equal(
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.ANIMAL.itemType,
         { species: 'Tiger', exhibit: 'Savanna' }
      ),
      'Tiger||Savanna'
   );
   assert.equal(
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.ATTRACTION.itemType,
         { name: 'Carousel' }
      ),
      'Carousel'
   );
   assert.equal(
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.TRANSPORTATION.itemType,
         { name: TestPlaces.transportation.ZOOMMOBILE, added_as_attraction: false }
      ),
      new TransportationScheduleItemKey(TestPlaces.transportation.ZOOMMOBILE, false).toWire()
   );
   assert.equal(
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.GUARDIANS_TALK.itemType,
         { name: AMUR_TIGER, start_time: TIME_1_30_PM }
      ),
      new GuardiansTalkScheduleItemKey(AMUR_TIGER, TIME_1_30_PM).toWire()
   );
   assert.equal(
      ScheduleItemSearcher.getItineraryItemKey(
         ScheduleItemKind.WILD_ENCOUNTER.itemType,
         { name: AFRICAN_RAINFOREST, start_time: TIME_2_00_PM }
      ).toWire(),
      new WildEncounterScheduleItemKey(AFRICAN_RAINFOREST, TIME_2_00_PM).toWire()
   );
   assert.equal(ScheduleItemSearcher.getItineraryItemKey('', { name: 'x' }), '');
});


test('Test_ExtractScheduleItemSearchRows_TestGuardiansAndWild_ExpectTagged', () => {

   assert.deepEqual(
      ScheduleItemSearcher.extractScheduleItemSearchRows(
         ScheduleItemKind.GUARDIANS_TALK.itemType,
         { guardians_talks: [{ name: TIGER_TALK, location: 'Eurasia' }] }
      ),
      [{
         name: TIGER_TALK,
         location: 'Eurasia',
         scheduleItemKind: ScheduleItemKind.GUARDIANS_TALK.itemType,
      }]
   );
   assert.deepEqual(
      ScheduleItemSearcher.extractScheduleItemSearchRows(
         ScheduleItemKind.WILD_ENCOUNTER.itemType,
         { wild_encounters: [{ name: 'Rainforest', meeting_spot: 'Africa' }] }
      ),
      [{
         name: 'Rainforest',
         meeting_spot: 'Africa',
         scheduleItemKind: ScheduleItemKind.WILD_ENCOUNTER.itemType,
      }]
   );
});


test('Test_FilterScheduleItemRowsExcludingScheduledOccurrences_TestUnknownKind_ExpectKept', () => {
   const originalKind = ScheduleItemSearcher.getScheduleItemRowKind;
   ScheduleItemSearcher.getScheduleItemRowKind = () => 'unknown';

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.getScheduleItemRowKind = originalKind;
   });


   assert.deepEqual(
      ScheduleItemSearcher.filterScheduleItemRowsExcludingScheduledOccurrences(
         [{ name: 'Mystery' }],
         {}
      ),
      [{ name: 'Mystery' }]
   );
});


test('Test_GetItineraryItemKey_TestAnimal_ExpectSpeciesExhibit', () => {
   const species = TestPlaces.animals.AFRICAN_LION;
   const exhibit = TestPlaces.exhibits.AFRICA_SAVANNA;
   const item = { species, exhibit };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.ANIMAL.itemType, item);

   assert.equal(key, [species, exhibit].join(ScheduleItemKeySeparator.VALUE));
});


test('Test_GetItineraryItemKey_TestAttraction_ExpectName', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const item = { name };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.ATTRACTION.itemType, item);

   assert.equal(key, name);
});


test('Test_GetItineraryItemKey_TestTransportationWithoutFlag_ExpectEmpty', () => {
   const item = { name: TestPlaces.transportation.ZOOMMOBILE };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.TRANSPORTATION.itemType, item);

   assert.equal(key, '');
});


test('Test_GetItineraryItemKey_TestTransportation_ExpectWireKey', () => {
   const name = TestPlaces.transportation.ZOOMMOBILE;
   const addedAsAttraction = false;
   const item = { name, added_as_attraction: addedAsAttraction };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.TRANSPORTATION.itemType, item);

   assert.equal(key, new TransportationScheduleItemKey(name, addedAsAttraction).toWire());
});


test('Test_GetItineraryItemKey_TestGuardiansTalkWithoutTime_ExpectEmpty', () => {
   const item = { name: AMUR_TIGER };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.GUARDIANS_TALK.itemType, item);

   assert.equal(key, '');
});


test('Test_GetItineraryItemKey_TestGuardiansTalk_ExpectWireKey', () => {
   const name = AMUR_TIGER;
   const startTime = TIME_14_00;
   const item = { name, start_time: startTime };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.GUARDIANS_TALK.itemType, item);

   assert.equal(key, new GuardiansTalkScheduleItemKey(name, startTime).toWire());
});


test('Test_GetItineraryItemKey_TestWildEncounterWithoutTime_ExpectNull', () => {
   const item = { name: AFRICAN_RAINFOREST };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.WILD_ENCOUNTER.itemType, item);

   assert.equal(key, null);
});


test('Test_GetItineraryItemKey_TestWildEncounter_ExpectKey', () => {
   const name = TestPlaces.animals.MASAI_GIRAFFE;
   const startTime = TIME_14_00;
   const item = { name, start_time: startTime };

   const key = ScheduleItemSearcher.getItineraryItemKey(ScheduleItemKind.WILD_ENCOUNTER.itemType, item);

   assert.deepEqual(key, new WildEncounterScheduleItemKey(name, startTime));
});
