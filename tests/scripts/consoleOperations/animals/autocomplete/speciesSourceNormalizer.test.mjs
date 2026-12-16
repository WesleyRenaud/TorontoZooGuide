import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { AnimalsClient } from '../../../../../scripts/api/animalsClient.js';
import { SpeciesProvider } from '../../../../../scripts/consoleOperations/animals/autocomplete/speciesProvider.js';
import { SpeciesSourceNormalizer } from '../../../../../scripts/consoleOperations/animals/autocomplete/speciesSourceNormalizer.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';

const AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION;

test('Test_NormalizeSpeciesList_TestDuplicatesAndWhitespace_ExpectUniqueSorted', () => {
   const amurTiger = TestPlaces.animals.AMUR_TIGER;
   const africanLion = TestPlaces.animals.AFRICAN_LION;
   const values = [`  ${amurTiger}  `, africanLion, amurTiger, '', '  ', null];

   const species = SpeciesSourceNormalizer.normalizeSpeciesList(values);

   assert.deepEqual(species, [africanLion, amurTiger]);
});


test('Test_NormalizeSpeciesList_TestNull_ExpectEmpty', () => {
   const value = null;

   const species = SpeciesSourceNormalizer.normalizeSpeciesList(value);

   assert.deepEqual(species, []);
});


test('Test_NormalizeSpeciesList_TestUndefined_ExpectEmpty', () => {
   const value = undefined;

   const species = SpeciesSourceNormalizer.normalizeSpeciesList(value);

   assert.deepEqual(species, []);
});


test('Test_NormalizeExhibitKey_TestWhitespace_ExpectTrimmed', () => {
   const exhibit = AFRICAN_RAINFOREST_PAVILION;
   const value = `  ${exhibit}  `;

   const key = SpeciesSourceNormalizer.normalizeExhibitKey(value);

   assert.equal(key, exhibit);
});


test('Test_NormalizeExhibitKey_TestNull_ExpectEmpty', () => {
   const value = null;

   const key = SpeciesSourceNormalizer.normalizeExhibitKey(value);

   assert.equal(key, '');
});


test('Test_NormalizeExhibitKey_TestUndefined_ExpectEmpty', () => {
   const value = undefined;

   const key = SpeciesSourceNormalizer.normalizeExhibitKey(value);

   assert.equal(key, '');
});


test('Test_NormalizeExhibitKey_TestBlank_ExpectEmpty', () => {
   const value = '   ';

   const key = SpeciesSourceNormalizer.normalizeExhibitKey(value);

   assert.equal(key, '');
});


test('Test_CreateAnimalSpeciesSource_TestLoadForExhibitUsesNormalizeExhibitKey_ExpectTrimmedExhibit', async () => {
   const exhibit = AFRICAN_RAINFOREST_PAVILION;
   const value = `  ${exhibit}  `;
   const blackCrake = 'Black Crake';
   const yellowVentedBulbul = 'Yellow-Vented Bulbul';
   const animals = [blackCrake, yellowVentedBulbul];
   const originalAnimals = AnimalsClient.getAnimalsInExhibit;
   const exhibitsRequested = [];

   AnimalsClient.getAnimalsInExhibit = async (requestedExhibit) => {
      exhibitsRequested.push(requestedExhibit);
      return animals;
   };

   using cleanup = deferCleanup(() => {
      AnimalsClient.getAnimalsInExhibit = originalAnimals;
   });

   const source = SpeciesProvider.createAnimalSpeciesSource();

   const species = await source.loadForExhibit(value);

   assert.deepEqual(exhibitsRequested, [exhibit]);
   assert.deepEqual(species, animals);
});
