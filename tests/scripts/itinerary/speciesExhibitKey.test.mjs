import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SpeciesExhibitKey } from '../../../scripts/itinerary/speciesExhibitKey.js';
import { EnclosureType } from '../../../scripts/shared/enums/enclosureType.js';
import { Position } from '../../../scripts/shared/enums/position.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_SAVANNA = 'African Savanna';
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;

test('Test_BuildSpeciesExhibitKey_TestNormalizedFields_ExpectJoinedKey', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const animal = {
      species: `  ${species}  `,
      exhibit: ` ${exhibit} `,
   };

   const key = SpeciesExhibitKey.buildSpeciesExhibitKey(animal);

   assert.equal(key, `${species.toLowerCase()}|${exhibit.toLowerCase()}`);
});


test('Test_BuildSpeciesExhibitKey_TestMissingExhibit_ExpectEmpty', () => {
   const animal = { species: AMUR_TIGER };

   const key = SpeciesExhibitKey.buildSpeciesExhibitKey(animal);

   assert.equal(key, '');
});


test('Test_BuildSpeciesExhibitKey_TestExhibitNotRequired_ExpectSpeciesKey', () => {
   const species = AMUR_TIGER;
   const animal = { species };

   const key = SpeciesExhibitKey.buildSpeciesExhibitKey(animal, { requireExhibit: false });

   assert.equal(key, `${species.toLowerCase()}|`);
});


test('Test_BuildAnimalViewingSpotKey_TestEnclosureName_ExpectSuffix', () => {
   const species = MASAI_GIRAFFE;
   const exhibit = AFRICAN_SAVANNA;
   const enclosureName = 'Giraffe House';
   const animal = {
      species,
      exhibit,
      enclosure_name: enclosureName,
   };

   const key = SpeciesExhibitKey.buildAnimalViewingSpotKey(animal);

   assert.equal(
      key,
      `${species.toLowerCase()}|${exhibit.toLowerCase()}|${enclosureName.toLowerCase()}`
   );
});


test('Test_BuildAnimalViewingSpotKey_TestEnclosureType_ExpectSuffix', () => {
   const species = MASAI_GIRAFFE;
   const exhibit = AFRICAN_SAVANNA;
   const animal = {
      species,
      exhibit,
      enclosure_type: EnclosureType.INDOOR,
   };

   const key = SpeciesExhibitKey.buildAnimalViewingSpotKey(animal);

   assert.equal(
      key,
      `${species.toLowerCase()}|${exhibit.toLowerCase()}|${EnclosureType.INDOOR.toLowerCase()}`
   );
});


test('Test_BuildAnimalViewingSpotKey_TestEmptySpecies_ExpectEmpty', () => {
   const animal = { species: '' };

   const key = SpeciesExhibitKey.buildAnimalViewingSpotKey(animal);

   assert.equal(key, '');
});


test('Test_BuildAnimalViewingSpotKey_TestSpeciesAndExhibit_ExpectJoinedKey', () => {
   const species = MASAI_GIRAFFE;
   const exhibit = AFRICAN_SAVANNA;
   const animal = { species, exhibit };

   const key = SpeciesExhibitKey.buildAnimalViewingSpotKey(animal);

   assert.equal(key, `${species.toLowerCase()}|${exhibit.toLowerCase()}`);
});


test('Test_BuildUniqueSpeciesExhibitEntries_TestDuplicates_ExpectMerged', () => {
   const lion = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const zebra = 'Grant\'s Zebra';
   const lowerLikelihood = 0.4;
   const higherLikelihood = 0.8;
   const animals = [
      { species: lion, exhibit, likelihood: lowerLikelihood },
      { species: lion, exhibit, likelihood: higherLikelihood },
      { species: zebra, exhibit },
      { species: 'Missing' },
   ];

   const entries = SpeciesExhibitKey.buildUniqueSpeciesExhibitEntries(
      animals,
      {
         mergeAnimals: (existing, animal) => ({
            ...existing,
            likelihood: Math.max(existing.likelihood ?? 0, animal.likelihood ?? 0),
         }),
      }
   );

   assert.equal(entries.length, 2);
   assert.equal(entries[Position.FIRST].item.likelihood, higherLikelihood);
   assert.equal(entries[Position.SECOND].item.species, zebra);
});


test('Test_BuildUniqueSpeciesExhibitEntries_TestFiltered_ExpectEmpty', () => {
   const animals = [{ species: AFRICAN_LION, exhibit: AFRICA_SAVANNA }];

   const filtered = SpeciesExhibitKey.buildUniqueSpeciesExhibitEntries(
      animals,
      { includeAnimal: () => false }
   );

   assert.deepEqual(filtered, []);
});
