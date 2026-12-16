import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { GuardiansTalkLinkedAnimalOpener } from '../../../../scripts/guardians/guardiansTalkLinkedAnimalOpener.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { GuardiansTalkTooltipRenderer } from '../../../../scripts/tooltips/renderers/guardiansTalkTooltipRenderer.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { ZooClockTimeHelper } from '../../../../scripts/shared/zooClockTimeHelper.js';

const AMUR_TIGER_TALK = 'Amur Tiger Talk';

installDomTestHooks();


test('Test_CreateCard_TestGuardiansTalk_ExpectNamedCard', () => {
   const name = AMUR_TIGER_TALK;
   const location = 'Eurasia';

   const card = GuardiansTalkTooltipRenderer.createCard({
      name,
      location,
      start_time: ZooClockTimeHelper.displayString(11, 30),
      end_time: ZooClockTimeHelper.displayString(12, 0),
   }, Position.FIRST);

   assert.equal(GuardiansTalkTooltipRenderer.key, 'guardiansTalk');
   assert.match(card.textContent, new RegExp(name));
   assert.match(card.textContent, new RegExp(location));
});


test('Test_CreateCard_TestLinkedAnimal_ExpectSpeciesLinkTitle', () => {
   const original = GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal;
   const name = AMUR_TIGER_TALK;
   const location = 'Eurasia';
   GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal = () => ({
      species: TestPlaces.animals.AMUR_TIGER,
      exhibit: location,
   });

   using cleanup = deferCleanup(() => {
      GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal = original;
   });

   const card = GuardiansTalkTooltipRenderer.createCard({
      name,
      location,
   }, Position.THIRD);

   assert.match(card.textContent, new RegExp(name));
   const titleLink = card.querySelector('.species-link');

   assert.equal(titleLink.textContent, name);
});
