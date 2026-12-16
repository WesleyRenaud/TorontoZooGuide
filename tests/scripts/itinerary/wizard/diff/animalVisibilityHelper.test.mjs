import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { AnimalVisibilityHelper } from '../../../../../scripts/itinerary/wizard/diff/animalVisibilityHelper.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;

test('Test_GetAnimalLikelihood_TestPercent_ExpectFraction', () => {
   const likelihoodPercent = 50;
   const animal = { likelihood: likelihoodPercent };

   const likelihood = AnimalVisibilityHelper.getAnimalLikelihood(animal);

   assert.equal(likelihood, likelihoodPercent / 100);
});


test('Test_GetAnimalLikelihood_TestMissing_ExpectNull', () => {
   const animal = {};

   const likelihood = AnimalVisibilityHelper.getAnimalLikelihood(animal);

   assert.equal(likelihood, null);
});


test('Test_BuildAnimalsBySpecies_TestBestLikelihood_ExpectMap', () => {
   const lion = AFRICAN_LION;
   const tiger = AMUR_TIGER;
   const lowerLikelihood = 20;
   const higherLikelihood = 80;
   const tigerLikelihood = 40;
   const animals = [
      { species: lion, likelihood: lowerLikelihood },
      { species: lion, likelihood: higherLikelihood },
      { species: tiger, likelihood: tigerLikelihood },
      { species: '', likelihood: 90 },
   ];

   const bySpecies = AnimalVisibilityHelper.buildAnimalsBySpecies(animals);

   assert.equal(bySpecies.size, 2);
   assert.equal(bySpecies.get(lion.toLowerCase()).likelihood, higherLikelihood);
   assert.equal(bySpecies.get(tiger.toLowerCase()).likelihood, tigerLikelihood);
});


test('Test_BuildAnimalsBySpecies_TestMissingLikelihoodKeepsCurrent_ExpectUnchanged', () => {
   const lion = AFRICAN_LION;
   const likelihood = 70;
   const animals = [
      { species: lion, likelihood },
      { species: lion },
   ];

   const bySpecies = AnimalVisibilityHelper.buildAnimalsBySpecies(animals);

   assert.equal(bySpecies.get(lion.toLowerCase()).likelihood, likelihood);
});


test('Test_BuildRemovedSpeciesKeys_TestAnimals_ExpectSet', () => {
   const lion = AFRICAN_LION;
   const tiger = AMUR_TIGER;
   const animals = [
      { species: lion },
      { species: tiger },
      { species: '' },
   ];

   const keys = AnimalVisibilityHelper.buildRemovedSpeciesKeys(animals);

   assert.equal(keys.has(lion.toLowerCase()), true);
   assert.equal(keys.has(tiger.toLowerCase()), true);
   assert.equal(keys.size, 2);
});
