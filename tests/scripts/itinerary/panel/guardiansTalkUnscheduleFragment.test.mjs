import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ConfirmFragment } from '../../../../scripts/itinerary/panel/components/confirmFragment.js';
import { GuardiansTalkUnscheduleFragment } from '../../../../scripts/itinerary/panel/guardiansTalkUnscheduleFragment.js';
import { ItineraryItemFormatter } from '../../../../scripts/itinerary/panel/itineraryItemFormatter.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const issueType = ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS;


test('Test_GetPrimaryGuardiansTalkFromUnscheduleIssues_TestWithTime_ExpectTalk', () => {
   const original = ItineraryItemFormatter.formatClockTime;
   const talkName = AMUR_TIGER;
   const talkTime = ZooClockTimeHelper.displayString(11, 0);
   ItineraryItemFormatter.formatClockTime = () => talkTime;

   using cleanup = deferCleanup(() => {
      ItineraryItemFormatter.formatClockTime = original;
   });

   const talk = GuardiansTalkUnscheduleFragment.getPrimaryGuardiansTalkFromUnscheduleIssues([
      { type: issueType, items: [{ name: talkName, start_time: talkTime }] },
   ]);

   assert.deepEqual(talk, { talkName, talkTime });
});


test('Test_ShowGuardiansTalkUnscheduleConfirmation_TestIssues_ExpectPopup', () => {
   const calls = [];
   const originalShow = ConfirmFragment.showItineraryConfirmPopup;
   const originalFormat = ItineraryItemFormatter.formatClockTime;
   const talkName = AMUR_TIGER;
   const mountEl = { id: 'mount' };
   ConfirmFragment.showItineraryConfirmPopup = (args) => { calls.push(args); };
   ItineraryItemFormatter.formatClockTime = () => '';

   using cleanup = deferCleanup(() => {
      ConfirmFragment.showItineraryConfirmPopup = originalShow;
      ItineraryItemFormatter.formatClockTime = originalFormat;
   });

   GuardiansTalkUnscheduleFragment.showGuardiansTalkUnscheduleConfirmation({
      issues: [{ type: issueType, items: [{ name: talkName }] }],
      mountEl,
   });

   const confirmation = calls.at(Position.FIRST);

   assert.equal(calls.length, 1);
   assert.equal(confirmation.title, Strings.itinerary.confirmation.guardiansTalkRescheduleTitle);
   assert.equal(
      confirmation.message,
      Strings.itinerary.confirmation.guardiansTalkRescheduleMessageWithoutTime(talkName)
   );
});


test('Test_ShowGuardiansTalkUnscheduleConfirmation_TestEmptyIssues_ExpectNoPopup', () => {
   const calls = [];
   const originalShow = ConfirmFragment.showItineraryConfirmPopup;
   const originalFormat = ItineraryItemFormatter.formatClockTime;
   const mountEl = { id: 'mount' };
   ConfirmFragment.showItineraryConfirmPopup = (args) => { calls.push(args); };
   ItineraryItemFormatter.formatClockTime = () => '';

   using cleanup = deferCleanup(() => {
      ConfirmFragment.showItineraryConfirmPopup = originalShow;
      ItineraryItemFormatter.formatClockTime = originalFormat;
   });

   GuardiansTalkUnscheduleFragment.showGuardiansTalkUnscheduleConfirmation({
      issues: [],
      mountEl,
   });

   assert.equal(calls.length, 0);
});
