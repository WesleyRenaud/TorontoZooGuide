import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { WildEncounterTooltipRenderer } from '../../../../scripts/tooltips/renderers/wildEncounterTooltipRenderer.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

installDomTestHooks();


test('Test_CreateCard_TestWildEncounter_ExpectNamedCard', () => {
   const name = TestPlaces.encounters.GIRAFFE_ENCOUNTER;
   const meetingSpot = 'African Savanna';

   const card = WildEncounterTooltipRenderer.createCard({
      name,
      meeting_spot: meetingSpot,
      start_time: ZooClockTimeHelper.displayString(13, 0),
      end_time: ZooClockTimeHelper.displayString(13, 30),
      link: 'https://example.test/giraffe',
   }, Position.FIRST);

   assert.equal(WildEncounterTooltipRenderer.key, 'wildEncounter');
   assert.match(card.textContent, new RegExp(name));
   assert.match(card.textContent, new RegExp(meetingSpot));
});
