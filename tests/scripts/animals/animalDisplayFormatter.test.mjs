import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { AnimalDisplayFormatter } from '../../../scripts/animals/animalDisplayFormatter.js';
import { TimelineLayoutConstants } from '../../../scripts/shared/timelineLayoutConstants.js';

const MARABOU_STORK = TestPlaces.animals.MARABOU_STORK;

test('Test_FormatSpeciesEnclosureLine_TestNullEnclosure_ExpectSpeciesOnly', () => {
   const species = MARABOU_STORK;
   const enclosureName = null;

   const line = AnimalDisplayFormatter.formatSpeciesEnclosureLine(species, enclosureName);

   assert.equal(line, species);
});


test('Test_FormatSpeciesEnclosureLine_TestBlankEnclosure_ExpectSpeciesOnly', () => {
   const species = MARABOU_STORK;
   const enclosureName = '';

   const line = AnimalDisplayFormatter.formatSpeciesEnclosureLine(species, enclosureName);

   assert.equal(line, species);
});


test('Test_FormatSpeciesEnclosureLine_TestEnclosureName_ExpectJoined', () => {
   const species = MARABOU_STORK;
   const enclosureName = 'White Rhino Viewing';

   const line = AnimalDisplayFormatter.formatSpeciesEnclosureLine(species, enclosureName);

   assert.equal(line, `${species}${TimelineLayoutConstants.DETAIL_SEPARATOR}${enclosureName}`);
});


test('Test_FormatSpeciesEnclosureLine_TestIndoorEnclosure_ExpectJoined', () => {
   const species = 'Golden Lion Tamarin';
   const enclosureName = 'Indoor';

   const line = AnimalDisplayFormatter.formatSpeciesEnclosureLine(species, enclosureName);

   assert.equal(line, `${species}${TimelineLayoutConstants.DETAIL_SEPARATOR}${enclosureName}`);
});


test('Test_FormatAnimalTitleSuffix_TestBlank_ExpectEmpty', () => {
   const enclosureName = '';

   const suffix = AnimalDisplayFormatter.formatAnimalTitleSuffix(enclosureName);

   assert.equal(suffix, enclosureName);
});


test('Test_FormatAnimalTitleSuffix_TestIndoor_ExpectSuffix', () => {
   const enclosureName = 'Indoor';

   const suffix = AnimalDisplayFormatter.formatAnimalTitleSuffix(enclosureName);

   assert.equal(suffix, `${TimelineLayoutConstants.DETAIL_SEPARATOR}${enclosureName}`);
});
