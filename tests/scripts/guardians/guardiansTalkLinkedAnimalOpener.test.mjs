import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { AnimalsClient } from '../../../scripts/api/animalsClient.js';
import { GuardiansTalkLinkedAnimalOpener } from '../../../scripts/guardians/guardiansTalkLinkedAnimalOpener.js';
import { SpeciesFragment } from '../../../scripts/overlays/speciesFragment.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_SAVANNA = 'African Savanna';

test('Test_GetGuardiansTalkLinkedAnimal_TestTalk_ExpectFirst', () => {
   const first = { species: AFRICAN_LION, exhibit: AFRICAN_SAVANNA };
   const talk = {
      linked_animals: [
         first,
         { species: TestPlaces.animals.AMUR_TIGER, exhibit: 'Eurasia' },
      ],
   };

   const linked = GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal(talk);

   assert.deepEqual(linked, first);
});


test('Test_GetGuardiansTalkLinkedAnimal_TestEmpty_ExpectNull', () => {
   const talk = {};

   const linked = GuardiansTalkLinkedAnimalOpener.getGuardiansTalkLinkedAnimal(talk);

   assert.equal(linked, null);
});


test('Test_OpenGuardiansTalkLinkedAnimal_TestLinked_ExpectOverlayOpened', async () => {
   const originalGet = AnimalsClient.getAnimalInformation;
   const originalOpen = SpeciesFragment.openAnimalSpeciesOverlay;
   const opened = [];
   const species = AFRICAN_LION;
   const exhibit = AFRICAN_SAVANNA;
   AnimalsClient.getAnimalInformation = async (linked) => ({ species: linked.species });
   SpeciesFragment.openAnimalSpeciesOverlay = (animal, options) => {
      opened.push({ animal, options });
   };

   using cleanup = deferCleanup(() => {
      AnimalsClient.getAnimalInformation = originalGet;
      SpeciesFragment.openAnimalSpeciesOverlay = originalOpen;
   });

   await GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal({
      linked_animals: [{ species, exhibit }],
   });

   assert.equal(opened.length, Position.SECOND);
   assert.equal(opened.at(Position.FIRST).animal.species, species);
});


test('Test_OpenGuardiansTalkLinkedAnimal_TestMissingLinked_ExpectNoOp', async () => {
   const originalOpen = SpeciesFragment.openAnimalSpeciesOverlay;
   let opened = false;
   SpeciesFragment.openAnimalSpeciesOverlay = () => { opened = true; };

   using cleanup = deferCleanup(() => {
      SpeciesFragment.openAnimalSpeciesOverlay = originalOpen;
   });

   await GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal({});

   assert.equal(opened, false);
});


test('Test_OpenGuardiansTalkLinkedAnimal_TestReturnFocusFallback_ExpectPassedThrough', async () => {
   const originalGet = AnimalsClient.getAnimalInformation;
   const originalOpen = SpeciesFragment.openAnimalSpeciesOverlay;
   const opened = [];
   const pin = { id: 'pin' };
   AnimalsClient.getAnimalInformation = async (linked) => ({ species: linked.species });
   SpeciesFragment.openAnimalSpeciesOverlay = (animal, options) => {
      opened.push(options);
   };

   using cleanup = deferCleanup(() => {
      AnimalsClient.getAnimalInformation = originalGet;
      SpeciesFragment.openAnimalSpeciesOverlay = originalOpen;
   });

   await GuardiansTalkLinkedAnimalOpener.openGuardiansTalkLinkedAnimal(
      { linked_animals: [{ species: AFRICAN_LION, exhibit: AFRICAN_SAVANNA }] },
      { returnFocusFallback: pin }
   );

   assert.equal(opened[0].returnFocusFallback, pin);
});
