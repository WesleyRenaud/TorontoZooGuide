import assert from 'node:assert/strict';
import { test } from 'node:test';

import { GroupConsecutiveTransportationLegGrouper } from '../../../../../scripts/itinerary/selectors/transportationSelector/groupConsecutiveTransportationLegGrouper.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';

const AFRICA_ZOOMOBILE_STATION = 'Africa Zoomobile Station';
const MAIN_ZOOMOBILE_STATION = 'Main Zoomobile Station';
const TIME_10_34_AM = '10:34 AM';
const TIME_9_00_AM = '9:00 AM';
const TIME_9_20_AM = '9:20 AM';
const TIME_9_30_AM = '9:30 AM';
const TUNDRA_ZOOMOBILE_STATION = 'Tundra Zoomobile Station';

test('Test_GroupConsecutiveTransportationLegSequences_TestTimeGaps_ExpectSplit', () => {
   const mainStation = MAIN_ZOOMOBILE_STATION;
   const canadianDomain = 'Canadian Domain Zoomobile Station';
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
      start_time: '10:24 AM',
      end_time: TIME_10_34_AM,
   };
   const fourthLeg = {
      from_station: africaStation,
      to_station: tundraStation,
      start_time: TIME_10_34_AM,
      end_time: '10:49 AM',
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
      end_time: '10:00 AM',
   };

   const sequences = GroupConsecutiveTransportationLegGrouper.groupConsecutiveTransportationLegSequences([
      firstLeg,
      secondLeg,
   ]);

   assert.equal(sequences.at(Position.FIRST).at(Position.FIRST), firstLeg);
   assert.equal(sequences.at(Position.LAST).at(Position.FIRST), secondLeg);
});
