import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { AnimalPresenter } from '../../../../../scripts/itinerary/wizard/diff/animalPresenter.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;

test('Test_BuildAnimalVisibilityChanges_TestReducedAndImproved_ExpectBuckets', () => {
   const lion = AFRICAN_LION;
   const tiger = AMUR_TIGER;
   const giraffe = MASAI_GIRAFFE;
   const minDelta = 0.2;
   const previousAnimals = [
      { species: lion, likelihood: 80 },
      { species: tiger, likelihood: 20 },
      { species: giraffe, likelihood: 50 },
   ];
   const validatedAnimals = [
      { species: lion, likelihood: 20 },
      { species: tiger, likelihood: 80 },
      { species: giraffe, likelihood: 55 },
   ];
   const removedAnimals = [{ species: giraffe }];

   const result = AnimalPresenter.buildAnimalVisibilityChanges(
      previousAnimals,
      validatedAnimals,
      removedAnimals,
      minDelta
   );

   assert.equal(result.reduced.length, 1);
   assert.equal(result.reduced[Position.FIRST].species, lion);
   assert.equal(result.improved.length, 1);
   assert.equal(result.improved[Position.FIRST].species, tiger);
});


test('Test_BuildAnimalVisibilityChanges_TestBelowMinDelta_ExpectEmpty', () => {
   const lion = AFRICAN_LION;
   const minDelta = 0.2;
   const previousAnimals = [{ species: lion, likelihood: 50 }];
   const validatedAnimals = [{ species: lion, likelihood: 55 }];

   const result = AnimalPresenter.buildAnimalVisibilityChanges(
      previousAnimals,
      validatedAnimals,
      [],
      minDelta
   );

   assert.deepEqual(result, { reduced: [], improved: [] });
});


test('Test_BuildAnimalVisibilityChanges_TestMissingValidatedOrLikelihood_ExpectSkipped', () => {
   const lion = AFRICAN_LION;
   const tiger = AMUR_TIGER;
   const giraffe = MASAI_GIRAFFE;
   const minDelta = 0.2;
   const previousAnimals = [
      { species: lion, likelihood: 80 },
      { species: tiger, likelihood: null },
      { species: giraffe },
   ];
   const validatedAnimals = [
      { species: tiger, likelihood: null },
      { species: giraffe, likelihood: 40 },
   ];

   const result = AnimalPresenter.buildAnimalVisibilityChanges(
      previousAnimals,
      validatedAnimals,
      [],
      minDelta
   );

   assert.deepEqual(result, { reduced: [], improved: [] });
});
