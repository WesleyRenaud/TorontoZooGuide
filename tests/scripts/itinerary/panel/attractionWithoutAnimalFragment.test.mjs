import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AttractionWithoutAnimalFragment } from '../../../../scripts/itinerary/panel/attractionWithoutAnimalFragment.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU;
const SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND;
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);

installDomTestHooks();


test('Test_ShowAttractionWithoutAnimalConfirmation_TestMessage_ExpectNoTime', () => {
   const attractionName = KANGAROO_WALK_THRU;
   let confirmed = false;

   AttractionWithoutAnimalFragment.showAttractionWithoutAnimalConfirmation({
      issues: [{
         type: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
         items: [{ name: attractionName }],
      }],
      onConfirm: () => {
         confirmed = true;
      },
   });

   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage?.textContent,
      AttractionWithoutAnimalFragment.ATTRACTION_WITHOUT_ANIMAL_CONFIG.getMessageWithoutTime(
         attractionName
      )
   );

   document.querySelector('.tzg-popup-confirm')?.click();

   assert.equal(confirmed, true);
});


test('Test_ShowAttractionWithoutAnimalConfirmation_TestMissingName_ExpectNoOp', () => {
   AttractionWithoutAnimalFragment.showAttractionWithoutAnimalConfirmation({
      issues: [{ type: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL, items: [] }],
      onConfirm: () => {
         throw new Error('should not confirm');
      },
   });

   const popup = document.querySelector('.tzg-popup');

   assert.equal(popup, null);
});


test('Test_GetAttractionsFromWithoutAnimalIssues_TestNamedItems_ExpectAttractions', () => {
   const splashIsland = SPLASH_ISLAND;
   const splashTime = TIME_2_00_PM;
   const kangaroo = KANGAROO_WALK_THRU;
   const issues = [{
      type: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
      items: [
         { name: splashIsland, start_time: splashTime },
         { name: kangaroo },
      ],
   }];

   const attractions = AttractionWithoutAnimalFragment.getAttractionsFromWithoutAnimalIssues(issues);

   assert.deepEqual(attractions, [
      { attractionName: splashIsland, attractionTime: splashTime },
      { attractionName: kangaroo },
   ]);
});


test('Test_AttractionWithoutAnimalMessage_TestWithTime_ExpectMessage', () => {
   const attractionName = SPLASH_ISLAND;
   const attractionTime = TIME_2_00_PM;

   const message = AttractionWithoutAnimalFragment.attractionWithoutAnimalMessage({
      attractionName,
      attractionTime,
   });

   assert.match(message, new RegExp(attractionName));
   assert.match(message, new RegExp(attractionTime.replace(':', '\\:')));
});


test('Test_ShowAttractionWithoutAnimalConfirmation_TestMessage_ExpectWithTime', () => {
   const attractionName = SPLASH_ISLAND;
   const attractionTime = TIME_2_00_PM;

   AttractionWithoutAnimalFragment.showAttractionWithoutAnimalConfirmation({
      issues: [{
         type: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
         items: [{ name: attractionName, start_time: attractionTime }],
      }],
      onConfirm: () => {},
   });

   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage?.textContent,
      AttractionWithoutAnimalFragment.ATTRACTION_WITHOUT_ANIMAL_CONFIG.getMessage(
         attractionName,
         attractionTime
      )
   );
});
