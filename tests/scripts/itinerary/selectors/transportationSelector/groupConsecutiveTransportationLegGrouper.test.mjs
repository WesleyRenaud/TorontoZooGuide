import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { GroupConsecutiveTransportationLegGrouper } from '../../../../../scripts/itinerary/selectors/transportationSelector/groupConsecutiveTransportationLegGrouper.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { ZooClockTimeHelper } from '../../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICA_ZOOMOBILE_STATION = TestPlaces.transportation.AFRICA_ZOOMOBILE_STATION;
const MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION;
const TIME_10_34_AM = ZooClockTimeHelper.displayString(10, 34);
const TIME_9_00_AM = ZooClockTimeHelper.displayString(9, 0);
const TIME_9_20_AM = ZooClockTimeHelper.displayString(9, 20);
const TIME_9_30_AM = ZooClockTimeHelper.displayString(9, 30);
const TUNDRA_ZOOMOBILE_STATION = TestPlaces.transportation.TUNDRA_ZOOMOBILE_STATION;

test('Test_GroupConsecutiveTransportationLegSequences_TestTimeGaps_ExpectSplit', () => {
   const mainStation = MAIN_ZOOMOBILE_STATION;
   const canadianDomain = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION;
   const africaStation = AFRICA_ZOOMOBILE_STATION;
   const tundraStation = TUNDRA_ZOOMOBILE_STATION;
   const firstLeg = {
      from_station: mainStation,
      to_station: canadianDomain,
      start_time: TIME_9_00_AM,
      end_time: TIME_9_20_AM,
   };
   const secondLeg = {
      from_station: canadianDomain,
      to_station: africaStation,
      start_time: TIME_9_20_AM,
      end_time: TIME_9_30_AM,
   };
   const thirdLeg = {
      from_station: canadianDomain,
      to_station: africaStation,
      start_time: ZooClockTimeHelper.displayString(10, 24),
      end_time: TIME_10_34_AM,
   };
   const fourthLeg = {
      from_station: africaStation,
      to_station: tundraStation,
      start_time: TIME_10_34_AM,
      end_time: ZooClockTimeHelper.displayString(10, 49),
   };

   const sequences = GroupConsecutiveTransportationLegGrouper.groupConsecutiveTransportationLegSequences([
      firstLeg,
      secondLeg,
      thirdLeg,
      fourthLeg,
   ]);

   assert.equal(sequences.at(Position.FIRST).at(Position.FIRST), firstLeg);
   assert.equal(sequences.at(Position.FIRST).at(Position.LAST), secondLeg);
   assert.equal(sequences.at(Position.LAST).at(Position.FIRST), thirdLeg);
   assert.equal(sequences.at(Position.LAST).at(Position.LAST), fourthLeg);
});


test('Test_GroupConsecutiveTransportationLegSequences_TestStationGaps_ExpectSplit', () => {
   const mainStation = MAIN_ZOOMOBILE_STATION;
   const africaStation = AFRICA_ZOOMOBILE_STATION;
   const tundraStation = TUNDRA_ZOOMOBILE_STATION;
   const firstLeg = {
      from_station: mainStation,
      to_station: africaStation,
      start_time: TIME_9_00_AM,
      end_time: TIME_9_30_AM,
   };
   const secondLeg = {
      from_station: tundraStation,
      to_station: mainStation,
      start_time: TIME_9_30_AM,
      end_time: ZooClockTimeHelper.displayString(10, 0),
   };

   const sequences = GroupConsecutiveTransportationLegGrouper.groupConsecutiveTransportationLegSequences([
      firstLeg,
      secondLeg,
   ]);

   assert.equal(sequences.at(Position.FIRST).at(Position.FIRST), firstLeg);
   assert.equal(sequences.at(Position.LAST).at(Position.FIRST), secondLeg);
});
