import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ItineraryValidator } from '../../../scripts/itinerary/itineraryValidator.js';
import { Position } from '../../../scripts/shared/enums/position.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_RAINFOREST = TestPlaces.exhibits.AFRICAN_RAINFOREST;
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const MARABOU_STORK = TestPlaces.animals.MARABOU_STORK;
const MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE;

test('Test_BuildItineraryValidationState_TestRemovedSaved_ExpectRemoved', () => {
   const africanLion = AFRICAN_LION;
   const africaSavanna = AFRICA_SAVANNA;
   const conservationCarousel = CONSERVATION_CAROUSEL;
   const africanRainforest = AFRICAN_RAINFOREST;
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: africanLion,
            exhibit: africaSavanna,
            old_likelihood: 90,
            likelihood: 0,
         },
      ],
      attractions: [
         {
            name: conservationCarousel,
            old_likelihood: 100,
            likelihood: 0,
         },
      ],
      guardiansTalks: [
         {
            name: africanLion,
            is_deleted: true,
         },
      ],
      wildEncounters: [
         {
            name: africanRainforest,
            is_deleted: true,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.hasChanges, true);
   assert.equal(validation.removed.animals[Position.FIRST].species, africanLion);
   assert.deepEqual(validation.reducedVisibility.animals, []);
   assert.equal(validation.removed.attractions[Position.FIRST].name, conservationCarousel);
   assert.equal(validation.removed.guardiansTalks[Position.FIRST].name, africanLion);
   assert.equal(validation.removed.wildEncounters[Position.FIRST].name, africanRainforest);
});


test('Test_BuildItineraryValidationState_TestVisibility_ExpectReducedAndImproved', () => {
   const africanPenguin = TestPlaces.animals.AFRICAN_PENGUIN;
   const amurTiger = TestPlaces.animals.AMUR_TIGER;
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: africanPenguin,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: 90,
            likelihood: 60,
         },
         {
            species: amurTiger,
            exhibit: EURASIA_WILDS,
            old_likelihood: 40,
            likelihood: 80,
         },
         {
            species: TestPlaces.animals.SNOW_LEOPARD,
            exhibit: EURASIA_WILDS,
            old_likelihood: 80,
            likelihood: 75,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.reducedVisibility.animals[Position.FIRST].species, africanPenguin);
   assert.equal(validation.improvedVisibility.animals[Position.FIRST].species, amurTiger);
   assert.equal(validation.hasChanges, true);
});


test('Test_BuildItineraryValidationState_TestUnchanged_ExpectNoChanges', () => {
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: AFRICAN_LION,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: 90,
            likelihood: 80,
         },
      ],
      attractions: [
         {
            name: 'Greenhouse',
            old_likelihood: 100,
            likelihood: 100,
         },
      ],
      guardiansTalks: [
         {
            name: AFRICAN_LION,
            is_deleted: false,
         },
      ],
      wildEncounters: [
         {
            name: AFRICAN_RAINFOREST,
            is_deleted: false,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.hasChanges, false);
});


test('Test_BuildItineraryValidationState_TestAddedAnimals_ExpectAdded', () => {
   const whiteRhino = 'White Rhino';
   const africanLion = AFRICAN_LION;
   const likelihoodBefore = 20;
   const likelihoodAfter = 80;
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: whiteRhino,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: likelihoodBefore,
            likelihood: likelihoodAfter,
            is_added: true,
         },
         {
            species: africanLion,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: 50,
            likelihood: 90,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   const addedAnimal = validation.added.animals[Position.FIRST];
   assert.equal(addedAnimal.species, whiteRhino);
   assert.equal(addedAnimal.likelihoodBefore, likelihoodBefore);
   assert.equal(addedAnimal.likelihoodAfter, likelihoodAfter);
   assert.equal(validation.improvedVisibility.animals[Position.FIRST].species, africanLion);
   assert.equal(validation.hasChanges, true);
});


test('Test_BuildItineraryValidationState_TestHighIndoor_ExpectNoVisibilityChange', () => {
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: MASAI_GIRAFFE,
            exhibit: AFRICA_SAVANNA,
            enclosure_type: TestPlaces.enclosures.INDOOR,
            old_likelihood: 100,
            likelihood: 100,
         },
         {
            species: MASAI_GIRAFFE,
            exhibit: AFRICA_SAVANNA,
            enclosure_type: TestPlaces.enclosures.OUTDOOR,
            old_likelihood: 100,
            likelihood: 78,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.hasChanges, false);
   assert.deepEqual(validation.reducedVisibility.animals, []);
   assert.deepEqual(validation.improvedVisibility.animals, []);
});


test('Test_BuildItineraryValidationState_TestZeroLikelihood_ExpectNotReduced', () => {
   const commonWarthog = 'Common Warthog';
   const marabouStork = MARABOU_STORK;
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: commonWarthog,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: 80,
            likelihood: 0,
         },
         {
            species: marabouStork,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: 60,
            likelihood: 0,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.removed.animals[Position.FIRST].species, commonWarthog);
   assert.equal(validation.removed.animals[Position.SECOND].species, marabouStork);
   assert.deepEqual(validation.reducedVisibility.animals, []);
});


test('Test_BuildItineraryValidationState_TestMissingOldLikelihood_ExpectIgnored', () => {
   const animalVisibilityChangeThreshold = 20;
   const itineraryAnimalMinLikelihood = 40;

   const validation = ItineraryValidator.buildItineraryValidationState({
      animals: [
         {
            species: AFRICAN_LION,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: null,
            likelihood: 90,
         },
         {
            species: MARABOU_STORK,
            exhibit: AFRICA_SAVANNA,
            old_likelihood: null,
            likelihood: 0,
         },
      ],
      attractions: [
         {
            name: 'Greenhouse',
            old_likelihood: null,
            likelihood: 100,
         },
         {
            name: CONSERVATION_CAROUSEL,
            old_likelihood: null,
            likelihood: 0,
         },
      ],
   }, {
      animalVisibilityChangeThreshold,
      itineraryAnimalMinLikelihood,
   });

   assert.equal(validation.hasChanges, false);
   assert.deepEqual(validation.removed.animals, []);
   assert.deepEqual(validation.reducedVisibility.animals, []);
   assert.deepEqual(validation.improvedVisibility.animals, []);
   assert.deepEqual(validation.removed.attractions, []);
});
