import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { GuardiansTalkWithoutAnimalFragment } from '../../../../scripts/itinerary/panel/guardiansTalkWithoutAnimalFragment.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const SHOULD_NOT_CONFIRM = 'should not confirm';
const WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO;

installDomTestHooks();


test('Test_GetGuardiansTalksFromWithoutAnimalIssues_TestNamedTalks_ExpectAll', () => {
   const kangaroo = WESTERN_GREY_KANGAROO;
   const kangarooTime = ZooClockTimeHelper.displayString(11, 0);
   const lion = AFRICAN_LION;
   const lionTime = ZooClockTimeHelper.displayString(14, 0);
   const issues = [{
      type: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
      items: [
         { name: kangaroo, start_time: kangarooTime },
         { name: lion, start_time: lionTime },
      ],
   }];

   const talks = GuardiansTalkWithoutAnimalFragment.getGuardiansTalksFromWithoutAnimalIssues(issues);

   assert.deepEqual(talks, [
      { talkName: kangaroo, talkTime: kangarooTime },
      { talkName: lion, talkTime: lionTime },
   ]);
});


test('Test_ShowGuardiansTalkWithoutAnimalConfirmation_TestMessage_ExpectNoTime', () => {
   const talkName = 'Komodo Dragon';
   let confirmed = false;

   GuardiansTalkWithoutAnimalFragment.showGuardiansTalkWithoutAnimalConfirmation({
      issues: [{
         type: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
         items: [{ name: talkName }],
      }],
      onConfirm: () => {
         confirmed = true;
      },
   });

   const popupMessage = document.querySelector('.tzg-popup-message');
   document.querySelector('.tzg-popup-confirm')?.click();

   assert.equal(
      popupMessage?.textContent,
      Strings.itinerary.confirmation.guardiansTalkWithoutAnimalMessageWithoutTime(talkName)
   );
   assert.equal(confirmed, true);
});


test('Test_ShowGuardiansTalkWithoutAnimalConfirmation_TestMultiple_ExpectNoOp', () => {
   GuardiansTalkWithoutAnimalFragment.showGuardiansTalkWithoutAnimalConfirmation({
      issues: [{
         type: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
         items: [
            { name: WESTERN_GREY_KANGAROO },
            { name: AFRICAN_LION },
         ],
      }],
      onConfirm: () => {
         throw new Error(SHOULD_NOT_CONFIRM);
      },
   });

   const popup = document.querySelector('.tzg-popup');

   assert.equal(popup, null);
});


test('Test_ShowGuardiansTalkWithoutAnimalConfirmation_TestMissingName_ExpectNoOp', () => {
   GuardiansTalkWithoutAnimalFragment.showGuardiansTalkWithoutAnimalConfirmation({
      issues: [{ type: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL, items: [] }],
      onConfirm: () => {
         throw new Error(SHOULD_NOT_CONFIRM);
      },
   });

   const popup = document.querySelector('.tzg-popup');

   assert.equal(popup, null);
});
