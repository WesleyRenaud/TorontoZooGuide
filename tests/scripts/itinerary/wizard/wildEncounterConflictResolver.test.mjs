import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItinerarySaveIssueItemType } from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { ScheduleItemKeySeparator } from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { ScheduleConflictChecker } from '../../../../scripts/itinerary/wizard/scheduleConflictChecker.js';
import { WildEncounterConflictResolver } from '../../../../scripts/itinerary/wizard/wildEncounterConflictResolver.js';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const TIME_13_00 = ZooClockTimeHelper.timeKeyString(13, 0);
const TIME_13_45 = ZooClockTimeHelper.timeKeyString(13, 45);
const TIME_14_00 = ZooClockTimeHelper.timeKeyString(14, 0);
const TIME_14_30 = ZooClockTimeHelper.timeKeyString(14, 30);
const WILD_ENCOUNTER_PENGUIN_MEETING_SPOT = 'Wild Encounter - Penguin Meeting Spot';
const firstEncounter = {
   name: TestPlaces.encounters.FROM_HOWLS_TO_HONKS,
   start_time: TIME_13_00,
   end_time: TIME_13_45,
   item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
   meeting_spot: 'Wild Encounter - Mayan Temple Meeting Spot',
};

const secondEncounter = {
   name: 'Great Barrier Reef',
   start_time: TIME_13_00,
   end_time: TIME_13_45,
   item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
   meeting_spot: TestPlaces.encounters.WILD_ENCOUNTER_EURASIA_MEETING_SPOT,
};

const thirdEncounter = {
   name: 'Savanna Safari',
   start_time: TIME_14_00,
   end_time: TIME_14_30,
   item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
   meeting_spot: WILD_ENCOUNTER_PENGUIN_MEETING_SPOT,
};

const fourthEncounter = {
   name: 'Guardians of Gorillas',
   start_time: TIME_14_30,
   end_time: ZooClockTimeHelper.timeKeyString(15, 0),
   item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
   meeting_spot: WILD_ENCOUNTER_PENGUIN_MEETING_SPOT,
};

const guardiansTalk = {
   name: AFRICAN_LION,
   start_time: TIME_14_00,
   end_time: TIME_14_30,
   item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
   location: AFRICA_SAVANNA,
};

const _emptyItinerary = {
   date: VisitDateValidator.isoDateString(2026, 6, 15),
   animals: [],
   attractions: [],
   guardiansTalks: [],
   wildEncounters: [],
};


function _toWire(encounter) {
   return [encounter.name, encounter.start_time, encounter.end_time].join(ScheduleItemKeySeparator.VALUE);
}


test('Test_GetWildEncounterConflictIssueStartTime_TestUsesTheEarliestEncounterTime_ExpectOk', () => {
   const issue = {
      items: [thirdEncounter, fourthEncounter],
   };

   const startTime = WildEncounterConflictResolver.getWildEncounterConflictIssueStartTime(issue);

   assert.equal(startTime, thirdEncounter.start_time);
});


test('Test_SortWildEncounterConflictIssuesByStartTime_TestOrdersGroupsByEarliestTime_ExpectOk', () => {
   const afternoonIssue = {
      items: [thirdEncounter, fourthEncounter],
   };
   const middayIssue = {
      items: [firstEncounter, secondEncounter],
   };

   const sorted = WildEncounterConflictResolver.sortWildEncounterConflictIssuesByStartTime([
      afternoonIssue,
      middayIssue,
   ]);

   assert.deepEqual(sorted, [middayIssue, afternoonIssue]);
});


test('Test_GetSelectedConflictItems_TestSameItemSelectedTwice_ExpectDeduplicated', () => {
   const conflictGroups = [
      { selection: { items: [firstEncounter, guardiansTalk] } },
      { selection: { items: [firstEncounter] } },
   ];

   const selected = WildEncounterConflictResolver.getSelectedConflictItems(conflictGroups);

   assert.deepEqual(selected, [firstEncounter, guardiansTalk]);
});


test('Test_HasWildEncounterConflictSelection_TestEmpty_ExpectFalse', () => {
   const conflictGroups = [];

   const hasSelection = WildEncounterConflictResolver.hasWildEncounterConflictSelection(conflictGroups);

   assert.equal(hasSelection, false);
});


test('Test_HasWildEncounterConflictSelection_TestIsFalseUntilAGroupHasASelection_ExpectOk', () => {
   const conflictGroups = [
      { selection: { items: [] } },
      { selection: { items: [thirdEncounter] } },
   ];

   const hasSelection = WildEncounterConflictResolver.hasWildEncounterConflictSelection(conflictGroups);

   assert.equal(hasSelection, true);
});


test('Test_HasUnresolvedWildEncounterConflictGroups_TestEmpty_ExpectFalse', () => {
   const conflictGroups = [];

   const unresolved = WildEncounterConflictResolver.hasUnresolvedWildEncounterConflictGroups(
      conflictGroups
   );

   assert.equal(unresolved, false);
});


test('Test_HasUnresolvedWildEncounterConflictGroups_TestDetectsPartialResolution_ExpectOk', () => {
   const conflictGroups = [
      { selection: { items: [firstEncounter] } },
      { selection: { items: [] } },
   ];

   const unresolved = WildEncounterConflictResolver.hasUnresolvedWildEncounterConflictGroups(
      conflictGroups
   );

   assert.equal(unresolved, true);
});


test('Test_HasUnresolvedWildEncounterConflictGroups_TestAllSelected_ExpectFalse', () => {
   const conflictGroups = [
      { selection: { items: [firstEncounter] } },
      { selection: { items: [thirdEncounter] } },
   ];

   const unresolved = WildEncounterConflictResolver.hasUnresolvedWildEncounterConflictGroups(
      conflictGroups
   );

   assert.equal(unresolved, false);
});


test('Test_HasUnresolvedWildEncounterConflictGroups_TestAllEmpty_ExpectFalse', () => {
   const conflictGroups = [
      { selection: { items: [] } },
      { selection: { items: [] } },
   ];

   const unresolved = WildEncounterConflictResolver.hasUnresolvedWildEncounterConflictGroups(
      conflictGroups
   );

   assert.equal(unresolved, false);
});


test('Test_IsGuardiansTalkConflictItem_TestTalk_ExpectTrue', () => {
   const isTalk = ScheduleConflictChecker.isGuardiansTalkConflictItem(guardiansTalk);

   assert.equal(isTalk, true);
});


test('Test_IsGuardiansTalkConflictItem_TestEncounter_ExpectFalse', () => {
   const isTalk = ScheduleConflictChecker.isGuardiansTalkConflictItem(firstEncounter);

   assert.equal(isTalk, false);
});


test('Test_BuildItineraryWithSelectedConflictResolutions_TestOmitsScheduleTimesForBackendTrimming_ExpectOk', () => {
   const itinerary = { ..._emptyItinerary };
   const encounterName = TestPlaces.animals.GRIZZLY_BEAR;
   const meetingSpot = 'Spot';
   const talkName = AFRICAN_LION;
   const location = AFRICA_SAVANNA;
   const encounter = {
      name: encounterName,
      start_time: TIME_13_00,
      end_time: TIME_13_45,
      item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
      meeting_spot: meetingSpot,
   };
   const talk = {
      name: talkName,
      start_time: ZooClockTimeHelper.timeKeyString(13, 30),
      end_time: TIME_14_00,
      item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
      location,
   };

   const resolved = WildEncounterConflictResolver.buildItineraryWithSelectedConflictResolutions(
      itinerary,
      [encounter, talk]
   );

   assert.deepEqual(resolved, {
      ...itinerary,
      guardiansTalks: [{
         name: talk.name,
         location: talk.location,
      }],
      wildEncounters: [{
         name: encounter.name,
         meeting_spot: encounter.meeting_spot,
      }],
   });
});


test('Test_BuildItineraryWithSelectedConflictResolutions_TestAppendsTalksAndEncounters_ExpectOk', () => {
   const itinerary = { ..._emptyItinerary };

   const resolved = WildEncounterConflictResolver.buildItineraryWithSelectedConflictResolutions(
      itinerary,
      [guardiansTalk, firstEncounter]
   );

   assert.deepEqual(resolved, {
      ...itinerary,
      guardiansTalks: [{
         name: guardiansTalk.name,
         location: guardiansTalk.location,
      }],
      wildEncounters: [{
         name: firstEncounter.name,
         meeting_spot: firstEncounter.meeting_spot,
      }],
   });
});


test('Test_ApplyConflictSelectionToItineraryDraft_TestNothingSelected_ExpectConflictingItemsDropped', () => {
   const issues = [{ items: [firstEncounter, secondEncounter] }];
   const draft = {
      guardiansTalks: [{ name: guardiansTalk.name }],
      wildEncounters: [_toWire(firstEncounter), _toWire(secondEncounter), _toWire(thirdEncounter)],
   };

   const result = WildEncounterConflictResolver.applyConflictSelectionToItineraryDraft(draft, issues, []);

   assert.deepEqual(result.wildEncounters, [_toWire(thirdEncounter)]);
   assert.deepEqual(result.guardiansTalks, [{ name: guardiansTalk.name }]);
});


test('Test_ApplyConflictSelectionToItineraryDraft_TestOneSelected_ExpectOnlySelectedKept', () => {
   const issues = [{ items: [firstEncounter, secondEncounter] }];
   const draft = {
      guardiansTalks: [],
      wildEncounters: [_toWire(firstEncounter), _toWire(secondEncounter)],
   };

   const result = WildEncounterConflictResolver.applyConflictSelectionToItineraryDraft(
      draft,
      issues,
      [firstEncounter]
   );

   assert.deepEqual(result.wildEncounters, [_toWire(firstEncounter)]);
});
