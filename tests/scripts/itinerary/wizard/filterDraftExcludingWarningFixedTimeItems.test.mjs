import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { FilterDraftExcludingWarningFixedTimeItems } from '../../../../scripts/itinerary/wizard/filterDraftExcludingWarningFixedTimeItems.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { ItinerarySaveIssueItemType } from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const TIME_11_00_AM = ZooClockTimeHelper.displayString(11, 0);
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);

test('Test_FilterDraftExcludingWarningFixedTimeItems_TestMatchingItems_ExpectRemoved', () => {
   const tiger = AMUR_TIGER;
   const lion = TestPlaces.animals.AFRICAN_LION;
   const capybara = 'Capybara';
   const tigerTime = TIME_11_00_AM;
   const lionTime = TIME_2_00_PM;
   const capybaraTime = ZooClockTimeHelper.displayString(15, 0);
   const draft = {
      guardiansTalks: [
         { name: tiger, start_time: tigerTime },
         { name: lion, start_time: lionTime },
      ],
      wildEncounters: [
         { name: capybara, start_time: capybaraTime },
      ],
   };
   const saveIssues = [{
      type: 'fixedTimeItemLongWait',
      items: [
         {
            name: tiger,
            start_time: tigerTime,
            item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
         },
         {
            name: capybara,
            item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
         },
      ],
   }];

   const filtered = FilterDraftExcludingWarningFixedTimeItems.filterDraftExcludingWarningFixedTimeItems(
      draft,
      saveIssues
   );

   assert.deepEqual(
      filtered.guardiansTalks.map((talk) => talk.name),
      [lion]
   );
   assert.deepEqual(filtered.wildEncounters, []);
});


test('Test_FilterDraftExcludingWarningFixedTimeItems_TestEndTimeOnly_ExpectMatched', () => {
   const kangaroo = TestPlaces.animals.WESTERN_GREY_KANGAROO;
   const tortoise = 'Aldabra Tortoise';
   const kangarooTime = TIME_11_00_AM;
   const tortoiseTime = TIME_2_00_PM;
   const kangarooEndTime = ZooClockTimeHelper.displayString(11, 30);
   const draft = {
      guardiansTalks: [
         {
            name: kangaroo,
            start_time: kangarooTime,
         },
         {
            name: tortoise,
            start_time: tortoiseTime,
         },
      ],
      wildEncounters: [],
   };
   const saveIssues = [{
      type: 'fixedTimeItemLongWait',
      items: [{
         name: kangaroo,
         item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
         start_time: kangarooTime,
         end_time: kangarooEndTime,
      }],
   }];

   const filtered = FilterDraftExcludingWarningFixedTimeItems.filterDraftExcludingWarningFixedTimeItems(
      draft,
      saveIssues
   );

   assert.deepEqual(
      filtered.guardiansTalks.map((talk) => talk.name),
      [tortoise]
   );
});


test('Test_FilterDraftExcludingWarningFixedTimeItems_TestVisitWindowOverflow_ExpectKept', () => {
   const tiger = AMUR_TIGER;
   const tigerTime = TIME_11_00_AM;
   const draft = {
      guardiansTalks: [
         { name: tiger, start_time: tigerTime },
      ],
      wildEncounters: [],
   };
   const saveIssues = [{
      type: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
      items: [{
         name: tiger,
         start_time: tigerTime,
         item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
      }],
   }];

   const filtered = FilterDraftExcludingWarningFixedTimeItems.filterDraftExcludingWarningFixedTimeItems(
      draft,
      saveIssues
   );

   assert.deepEqual(
      filtered.guardiansTalks.map((talk) => talk.name),
      [tiger]
   );
});
