import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { GuardiansTalkLinkedAnimalNormalizer } from '../../../scripts/guardians/guardiansTalkLinkedAnimalNormalizer.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

test('Test_NormalizeGuardiansTalkLinkedAnimals_TestValidRows_ExpectTrimmed', () => {
   const lion = AFRICAN_LION;
   const savanna = 'African Savanna';
   const tiger = TestPlaces.animals.AMUR_TIGER;
   const eurasia = 'Eurasia';
   const rows = [
      { species: `  ${lion}  `, exhibit: `  ${savanna}  ` },
      { species: tiger, exhibit: eurasia },
   ];

   const linked = GuardiansTalkLinkedAnimalNormalizer.normalizeGuardiansTalkLinkedAnimals(rows);

   assert.deepEqual(linked, [
      { species: lion, exhibit: savanna },
      { species: tiger, exhibit: eurasia },
   ]);
});


test('Test_NormalizeGuardiansTalkLinkedAnimals_TestIncompleteRows_ExpectFiltered', () => {
   const rows = [
      { species: AFRICAN_LION, exhibit: '' },
      { species: '', exhibit: 'Eurasia' },
      null,
      'skip',
   ];

   const linked = GuardiansTalkLinkedAnimalNormalizer.normalizeGuardiansTalkLinkedAnimals(rows);

   assert.deepEqual(linked, []);
});
