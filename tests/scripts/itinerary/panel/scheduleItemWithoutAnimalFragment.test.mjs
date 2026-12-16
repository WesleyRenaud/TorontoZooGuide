import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ScheduleItemWithoutAnimalFragment } from '../../../../scripts/itinerary/panel/scheduleItemWithoutAnimalFragment.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU;
const SHOULD_NOT_CONFIRM = 'should not confirm';
const SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND;
const TIME_2_00_PM = ZooClockTimeHelper.displayString(14, 0);
const WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO;

installDomTestHooks();

const guardiansTalkConfig = Object.freeze({
   issueType: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
   nameKey: 'talkName',
   timeKey: 'talkTime',
   getTitle: () => Strings.itinerary.confirmation.guardiansTalkWithoutAnimalTitle,
   getMessage: (name, time) => Strings.itinerary.confirmation.guardiansTalkWithoutAnimalMessage(name, time),
   getMessageWithoutTime: (name) => Strings.itinerary.confirmation.guardiansTalkWithoutAnimalMessageWithoutTime(name),
   getBodyMessage: (name, time, strings) => strings.guardiansTalkWithoutAnimalMessage(name, time),
   getBodyMessageWithoutTime: (name, strings) => strings.guardiansTalkWithoutAnimalMessageWithoutTime(name),
   getConfirmPrompt: () => '',
});

const attractionConfig = Object.freeze({
   issueType: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
   nameKey: 'attractionName',
   timeKey: 'attractionTime',
   getTitle: () => Strings.itinerary.confirmation.attractionWithoutAnimalTitle,
   getMessage: (name, time) => {
      const strings = Strings.itinerary.confirmation;

      return `${strings.attractionWithoutAnimalBody(name, time)}${strings.attractionWithoutAnimalConfirmPrompt}`;
   },
   getMessageWithoutTime: (name) => {
      const strings = Strings.itinerary.confirmation;

      return `${strings.attractionWithoutAnimalBodyWithoutTime(name)}${strings.attractionWithoutAnimalConfirmPrompt}`;
   },
   getBodyMessage: (name, time, strings) => strings.attractionWithoutAnimalBody(name, time),
   getBodyMessageWithoutTime: (name, strings) => strings.attractionWithoutAnimalBodyWithoutTime(name),
   getConfirmPrompt: (strings) => strings.attractionWithoutAnimalConfirmPrompt,
});


test('Test_GetItemsFromWithoutAnimalIssues_TestNamedItems_ExpectAll', () => {
   const kangaroo = WESTERN_GREY_KANGAROO;
   const kangarooTime = ZooClockTimeHelper.displayString(11, 0);
   const lion = AFRICAN_LION;
   const lionTime = TIME_2_00_PM;
   const issues = [{
      type: guardiansTalkConfig.issueType,
      items: [
         { name: kangaroo, start_time: kangarooTime },
         { name: lion, start_time: lionTime },
      ],
   }];

   const items = ScheduleItemWithoutAnimalFragment.getItemsFromWithoutAnimalIssues(
      issues,
      guardiansTalkConfig
   );

   assert.deepEqual(items, [
      { [guardiansTalkConfig.nameKey]: kangaroo, [guardiansTalkConfig.timeKey]: kangarooTime },
      { [guardiansTalkConfig.nameKey]: lion, [guardiansTalkConfig.timeKey]: lionTime },
   ]);
});


test('Test_GetItemsFromWithoutAnimalIssues_TestPaddedAndBlankNames_ExpectTrimmedAndSkipped', () => {
   const kangaroo = KANGAROO_WALK_THRU;
   const splashIsland = SPLASH_ISLAND;
   const issues = [{
      type: attractionConfig.issueType,
      items: [
         { name: `  ${kangaroo}  ` },
         { name: '' },
         { name: splashIsland },
      ],
   }];

   const items = ScheduleItemWithoutAnimalFragment.getItemsFromWithoutAnimalIssues(
      issues,
      attractionConfig
   );

   assert.deepEqual(items, [
      { [attractionConfig.nameKey]: kangaroo },
      { [attractionConfig.nameKey]: splashIsland },
   ]);
});


test('Test_WithoutAnimalMessage_TestWithTime_ExpectBody', () => {
   const attractionName = SPLASH_ISLAND;
   const attractionTime = TIME_2_00_PM;

   const message = ScheduleItemWithoutAnimalFragment.withoutAnimalMessage({
      attractionName,
      attractionTime,
   }, attractionConfig);

   assert.equal(message, attractionConfig.getBodyMessage(attractionName, attractionTime, Strings.itinerary.confirmation));
});


test('Test_WithoutAnimalMessage_TestWithConfirmPrompt_ExpectPrompt', () => {
   const attractionName = KANGAROO_WALK_THRU;

   const message = ScheduleItemWithoutAnimalFragment.withoutAnimalMessage({
      attractionName,
   }, attractionConfig, {
      includeConfirmPrompt: true,
      strings: Strings.itinerary.confirmation,
   });

   assert.equal(message, attractionConfig.getMessageWithoutTime(attractionName));
});


test('Test_ShowWithoutAnimalConfirmation_TestMessage_ExpectNoTime', () => {
   const talkName = 'Komodo Dragon';
   let confirmed = false;

   ScheduleItemWithoutAnimalFragment.showWithoutAnimalConfirmation({
      issues: [{
         type: guardiansTalkConfig.issueType,
         items: [{ name: talkName }],
      }],
      onConfirm: () => {
         confirmed = true;
      },
   }, guardiansTalkConfig);

   const popupMessage = document.querySelector('.tzg-popup-message');
   document.querySelector('.tzg-popup-confirm')?.click();

   assert.equal(popupMessage?.textContent, guardiansTalkConfig.getMessageWithoutTime(talkName));
   assert.equal(confirmed, true);
});


test('Test_ShowWithoutAnimalConfirmation_TestMultiple_ExpectNoOp', () => {
   ScheduleItemWithoutAnimalFragment.showWithoutAnimalConfirmation({
      issues: [{
         type: guardiansTalkConfig.issueType,
         items: [
            { name: WESTERN_GREY_KANGAROO },
            { name: AFRICAN_LION },
         ],
      }],
      onConfirm: () => {
         throw new Error(SHOULD_NOT_CONFIRM);
      },
   }, guardiansTalkConfig);

   const popup = document.querySelector('.tzg-popup');

   assert.equal(popup, null);
});


test('Test_ShowWithoutAnimalConfirmation_TestMissingName_ExpectNoOp', () => {
   ScheduleItemWithoutAnimalFragment.showWithoutAnimalConfirmation({
      issues: [{ type: attractionConfig.issueType, items: [] }],
      onConfirm: () => {
         throw new Error(SHOULD_NOT_CONFIRM);
      },
   }, attractionConfig);

   const popup = document.querySelector('.tzg-popup');

   assert.equal(popup, null);
});
