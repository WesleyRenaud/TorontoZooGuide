import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ScheduleTimeConflictView } from '../../../../scripts/itinerary/panel/scheduleTimeConflictView.js';
import { AssetKeyNormalizer } from '../../../../scripts/assets/assetKeyNormalizer.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import { ItinerarySaveIssueItemType } from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const TIME_13_00 = ZooClockTimeHelper.timeKeyString(13, 0);
const TIME_13_45 = ZooClockTimeHelper.timeKeyString(13, 45);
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

const guardiansTalk = {
   name: TestPlaces.animals.AFRICAN_LION,
   start_time: ZooClockTimeHelper.timeKeyString(14, 0),
   end_time: ZooClockTimeHelper.timeKeyString(14, 30),
   item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
   location: TestPlaces.exhibits.AFRICA_SAVANNA,
};

installDomTestHooks();


test('Test_BuildWildEncounterConflictImageSrc_TestName_ExpectPath', () => {
   const src = ScheduleTimeConflictView.buildWildEncounterConflictImageSrc(firstEncounter);

   assert.equal(
      src,
      `images/details/wild-encounters/${AssetKeyNormalizer.normalize(firstEncounter.name)}.png`
   );
});


test('Test_BuildGuardiansTalkConflictImageSrc_TestLocation_ExpectPath', () => {
   const src = ScheduleTimeConflictView.buildGuardiansTalkConflictImageSrc(guardiansTalk);

   assert.equal(
      src,
      `images/details/guardians-talks/${AssetKeyNormalizer.normalize(guardiansTalk.location)}/${AssetKeyNormalizer.normalize(guardiansTalk.name)}.png`
   );
});


test('Test_BuildWildEncounterConflictImageSrc_TestBlankName_ExpectNull', () => {
   const item = { name: '' };

   const src = ScheduleTimeConflictView.buildWildEncounterConflictImageSrc(item);

   assert.equal(src, null);
});


test('Test_CreateSaveIssuesContent_TestNonWildEncounter_ExpectEmpty', () => {
   const issues = [{ type: 'otherIssue', items: [firstEncounter] }];

   const { content, conflictGroups } = ScheduleTimeConflictView.createSaveIssuesContent(issues);

   assert.equal(content.className, 'itin-save-issues');
   assert.equal(content.children.length, 0);
   assert.deepEqual(conflictGroups, []);
});


test('Test_CreateSaveIssuesContent_TestConflictRows_ExpectRendered', () => {
   const issues = [{
      type: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
      items: [secondEncounter, firstEncounter],
   }];

   const { content, conflictGroups } = ScheduleTimeConflictView.createSaveIssuesContent(issues);

   const section = content.querySelector('.itin-save-issue-section');
   const rows = content.querySelectorAll('.itin-save-issue-conflict-row');
   const buttons = content.querySelectorAll('.itin-save-issue-select-btn');

   assert.ok(section);
   assert.equal(
      section?.querySelector('.itin-save-issue-section-title')?.textContent,
      Strings.itinerary.confirmation.scheduleConflictsTitle
   );
   assert.equal(rows.length, issues.at(Position.FIRST).items.length);
   assert.equal(buttons.length, issues.at(Position.FIRST).items.length);
   assert.equal(conflictGroups.length, 1);
   assert.equal(conflictGroups.at(Position.FIRST).items.length, issues.at(Position.FIRST).items.length);
   assert.deepEqual(
      new Set(
         [...rows].map(
            (row) => row.querySelector('.animal-result-species')?.textContent
         )
      ),
      new Set([firstEncounter.name, secondEncounter.name])
   );
   assert.ok(
      [...rows].every((row) => row.querySelector('.animal-result-exhibit'))
   );
});


test('Test_CreateSaveIssuesContent_TestToggleAdd_ExpectSelectedRemove', () => {
   const issues = [{
      type: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
      items: [firstEncounter, secondEncounter],
   }];

   const { content } = ScheduleTimeConflictView.createSaveIssuesContent(issues);
   const [firstButton, secondButton] = content.querySelectorAll('.itin-save-issue-select-btn');

   firstButton?.click();

   assert.equal(firstButton?.textContent, Strings.itinerary.actions.remove);
   assert.equal(firstButton?.classList.contains('is-added'), true);
   assert.equal(secondButton?.disabled, true);
});
