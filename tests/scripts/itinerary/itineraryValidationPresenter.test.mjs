import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryValidationPresenter } from '../../../scripts/itinerary/itineraryValidationPresenter.js';
import { Position } from '../../../scripts/shared/enums/position.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK;

test('Test_MaxStoredLikelihood_TestValues_ExpectMax', () => {
   const first = 10;
   const second = 40;

   const max = ItineraryValidationPresenter.maxStoredLikelihood(null, '', first, second);

   assert.equal(max, Math.max(first, second));
});


test('Test_MaxStoredLikelihood_TestEmpty_ExpectNull', () => {
   const max = ItineraryValidationPresenter.maxStoredLikelihood(null, '');

   assert.equal(max, null);
});


test('Test_AggregateAnimalsForVisibilityComparison_TestSameKey_ExpectMaxLikelihood', () => {
   const lion = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const tiger = AMUR_TIGER;
   const tigerExhibit = TUNDRA_TREK;
   const lowerLikelihood = 20;
   const higherLikelihood = 50;
   const oldLikelihood = 10;
   const animals = [
      { species: lion, exhibit, likelihood: lowerLikelihood, old_likelihood: oldLikelihood },
      { species: lion, exhibit, likelihood: higherLikelihood, old_likelihood: 5 },
      { species: tiger, exhibit: tigerExhibit, likelihood: 30, old_likelihood: 40 },
      { species: '', exhibit, likelihood: 99 },
   ];

   const aggregated = ItineraryValidationPresenter.aggregateAnimalsForVisibilityComparison(animals);

   assert.equal(aggregated.length, 2);
   assert.equal(
      aggregated.find((row) => row.species === lion).likelihood,
      higherLikelihood
   );
   assert.equal(
      aggregated.find((row) => row.species === lion).old_likelihood,
      oldLikelihood
   );
});


test('Test_HasMeaningfulVisibilityChange_TestAboveThreshold_ExpectTrue', () => {
   const oldLikelihood = 80;
   const likelihood = 40;
   const threshold = 20;
   const animal = { old_likelihood: oldLikelihood, likelihood };

   const hasChange = ItineraryValidationPresenter.hasMeaningfulVisibilityChange(
      animal,
      threshold
   );

   assert.equal(hasChange, true);
});


test('Test_HasMeaningfulVisibilityChange_TestBelowThreshold_ExpectFalse', () => {
   const oldLikelihood = 50;
   const likelihood = 45;
   const threshold = 20;
   const animal = { old_likelihood: oldLikelihood, likelihood };

   const hasChange = ItineraryValidationPresenter.hasMeaningfulVisibilityChange(
      animal,
      threshold
   );

   assert.equal(hasChange, false);
});


test('Test_HasMeaningfulVisibilityChange_TestMissingOld_ExpectFalse', () => {
   const likelihood = 40;
   const threshold = 20;
   const animal = { old_likelihood: null, likelihood };

   const hasChange = ItineraryValidationPresenter.hasMeaningfulVisibilityChange(
      animal,
      threshold
   );

   assert.equal(hasChange, false);
});


test('Test_BuildRemovedAnimals_TestBelowMin_ExpectVisibilityFields', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const likelihood = 5;
   const oldLikelihood = 40;
   const minLikelihood = 10;
   const animals = [
      { species, exhibit, likelihood, old_likelihood: oldLikelihood },
      { species: AMUR_TIGER, exhibit: TUNDRA_TREK, likelihood: 50, old_likelihood: oldLikelihood },
      { species: TestPlaces.animals.GRIZZLY_BEAR, exhibit: TestPlaces.exhibits.CANADIAN_DOMAIN, likelihood },
   ];

   const removed = ItineraryValidationPresenter.buildRemovedAnimals(animals, minLikelihood);

   assert.deepEqual(removed, [{
      species,
      exhibit,
      likelihood,
      old_likelihood: oldLikelihood,
      likelihoodBefore: oldLikelihood,
      likelihoodAfter: likelihood,
   }]);
});


test('Test_BuildReducedAndImprovedVisibilityAnimals_TestDirection_ExpectBuckets', () => {
   const reducedAnimal = {
      species: AFRICAN_LION,
      exhibit: AFRICA_SAVANNA,
      likelihood: 20,
      old_likelihood: 80,
      is_added: false,
   };
   const improvedAnimal = {
      species: AMUR_TIGER,
      exhibit: TUNDRA_TREK,
      likelihood: 90,
      old_likelihood: 40,
      is_added: false,
   };
   const threshold = 20;
   const minLikelihood = 10;
   const animals = [
      reducedAnimal,
      improvedAnimal,
      {
         species: TestPlaces.animals.SNOW_LEOPARD,
         exhibit: TestPlaces.exhibits.EURASIA_WILDS,
         likelihood: 5,
         old_likelihood: 80,
         is_added: false,
      },
      {
         species: TestPlaces.animals.MASAI_GIRAFFE,
         exhibit: AFRICA_SAVANNA,
         likelihood: 70,
         old_likelihood: 40,
         is_added: true,
      },
   ];

   const reduced = ItineraryValidationPresenter.buildReducedVisibilityAnimals(
      animals,
      threshold,
      minLikelihood
   );
   const improved = ItineraryValidationPresenter.buildImprovedVisibilityAnimals(
      animals,
      threshold
   );

   assert.equal(reduced.length, 1);
   assert.equal(reduced[Position.FIRST].species, reducedAnimal.species);
   assert.equal(improved.length, 1);
   assert.equal(improved[Position.FIRST].species, improvedAnimal.species);
});


test('Test_BuildAddedAnimals_TestFlag_ExpectAddedOnly', () => {
   const added = { species: AFRICAN_LION, is_added: true, likelihood: 50 };
   const existing = { species: AMUR_TIGER, is_added: false, likelihood: 50 };
   const animals = [added, existing];

   const addedAnimals = ItineraryValidationPresenter.buildAddedAnimals(animals);

   assert.deepEqual(addedAnimals, [{
      ...added,
      likelihoodBefore: undefined,
      likelihoodAfter: added.likelihood,
   }]);
});


test('Test_BuildRemovedAttractions_TestBelowMin_ExpectRemoved', () => {
   const minLikelihood = 10;
   const attractions = [
      { name: TestPlaces.attractions.CONSERVATION_CAROUSEL, likelihood: 2, old_likelihood: 40 },
   ];

   const removed = ItineraryValidationPresenter.buildRemovedAttractions(
      attractions,
      minLikelihood
   );

   assert.equal(removed.length, 1);
});


test('Test_BuildRemovedScheduledItems_TestDeletedFlag_ExpectFiltered', () => {
   const deleted = { name: TestPlaces.talks.LION_TALK, is_deleted: true };
   const kept = { name: TestPlaces.transportation.ZOOMMOBILE, is_deleted: false };
   const items = [deleted, kept];

   const removed = ItineraryValidationPresenter.buildRemovedScheduledItems(items);

   assert.deepEqual(removed, [deleted]);
});
