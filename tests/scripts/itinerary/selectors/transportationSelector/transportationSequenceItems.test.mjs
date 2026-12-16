import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { TransportationSequenceItems } from '../../../../../scripts/itinerary/selectors/transportationSelector/transportationSequenceItems.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION;
const CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION;
const EURASIA_ZOOMOBILE_STATION = TestPlaces.transportation.EURASIA_ZOOMOBILE_STATION;
const MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION;
const TIME_10_34_AM = ZooClockTimeHelper.displayString(10, 34);
const TIME_10_49_AM = ZooClockTimeHelper.displayString(10, 49);
const TIME_11_04_AM = ZooClockTimeHelper.displayString(11, 4);
const TIME_9_20_AM = ZooClockTimeHelper.displayString(9, 20);
const TUNDRA_ZOOMOBILE_STATION = TestPlaces.transportation.TUNDRA_ZOOMOBILE_STATION;
const firstStart = ZooClockTimeHelper.displayString(9, 0);
const firstEnd = ZooClockTimeHelper.displayString(9, 30);
const secondStart = ZooClockTimeHelper.displayString(10, 24);
const secondEnd = ZooClockTimeHelper.displayString(11, 19);

const DISCONTINUOUS_ZOOMOBILE = {
   name: TestPlaces.transportation.ZOOMMOBILE,
   added_as_attraction: false,
   bulk_transit_evaluated: true,
   start_time: firstStart,
   end_time: secondEnd,
   legs: [
      {
         from_station: MAIN_ZOOMOBILE_STATION,
         to_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
         start_time: firstStart,
         end_time: TIME_9_20_AM,
      },
      {
         from_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
         to_station: AFRICA_ZOOMOBILE_STATION,
         start_time: TIME_9_20_AM,
         end_time: firstEnd,
      },
      {
         from_station: CANADIAN_DOMAIN_ZOOMOBILE_STATION,
         to_station: AFRICA_ZOOMOBILE_STATION,
         start_time: secondStart,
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
         end_time: secondEnd,
      },
   ],
};


test('Test_BuildTransportationSequenceItems_TestDiscontinuous_ExpectSplit', () => {
   const sequences = TransportationSequenceItems.buildTransportationSequenceItems(DISCONTINUOUS_ZOOMOBILE);

   assert.equal(sequences.at(Position.FIRST).start_time, firstStart);
   assert.equal(sequences.at(Position.FIRST).end_time, firstEnd);
   assert.equal(
      sequences.at(Position.FIRST).legs.length,
      2
   );
   assert.equal(sequences.at(Position.LAST).start_time, secondStart);
   assert.equal(sequences.at(Position.LAST).end_time, secondEnd);
   assert.equal(sequences.at(Position.LAST).legs.length, 4);
});


test('Test_ExpandTransportationListItems_TestNoLegs_ExpectUnchanged', () => {
   const transportations = [
      {
         name: TestPlaces.transportation.ZOOMMOBILE,
         added_as_attraction: false,
         bulk_transit_evaluated: true,
         legs: [],
      },
   ];

   const expanded = TransportationSequenceItems.expandTransportationListItems(
      transportations,
      { splitSequences: true }
   );

   assert.deepEqual(expanded, transportations);
});


test('Test_ExpandTransportationListItems_TestSplitEnabled_ExpectExpanded', () => {
   const expanded = TransportationSequenceItems.expandTransportationListItems(
      [DISCONTINUOUS_ZOOMOBILE],
      { splitSequences: true }
   );

   assert.equal(expanded.at(Position.FIRST).legs.length, 2);
   assert.equal(expanded.at(Position.LAST).legs.length, 4);
});


test('Test_ExpandTransportationListItems_TestDefault_ExpectUnchanged', () => {
   const items = [DISCONTINUOUS_ZOOMOBILE];

   const expanded = TransportationSequenceItems.expandTransportationListItems(items);

   assert.deepEqual(expanded, items);
});
