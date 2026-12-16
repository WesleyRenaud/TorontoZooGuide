import assert from 'node:assert/strict';
import { test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { RegionStore } from '../../../../../scripts/itinerary/selectors/regionSelector/regionStore.js';
import { AnimalIdentity } from '../../../../../scripts/itinerary/animalIdentity.js';
import { ScheduleItemKeySeparator } from '../../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN;
const AFRICA_RAINFOREST = 'Africa Rainforest';
const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const WATUSI_CATTLE = 'Watusi Cattle';

test('Test_GetExhibitNamesFromAnimals_TestNormalizedAnimals_ExpectDedupedExhibits', () => {
   const savanna = AFRICA_SAVANNA;
   const eurasia = EURASIA_WILDS;
   const animals = [
      { species: AFRICAN_LION, exhibit: savanna },
      { species: AFRICAN_PENGUIN, exhibit: savanna },
      { species: TestPlaces.animals.AMUR_TIGER, exhibit: eurasia },
   ];

   const exhibits = RegionStore.getExhibitNamesFromAnimals(animals);

   assert.deepEqual(exhibits, [savanna, eurasia]);
});


test('Test_OmitRemovedAnimals_TestRemovalKeys_ExpectFiltered', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const penguin = { species: AFRICAN_PENGUIN, exhibit: AFRICA_SAVANNA };
   const animals = [lion, penguin];
   const removedKeys = new Set([AnimalIdentity.buildAnimalIdentityStorageKey(penguin)]);

   const remaining = RegionStore.omitRemovedAnimals(animals, removedKeys);

   assert.equal(remaining.at(Position.FIRST).species, lion.species);
   assert.equal(remaining.length, 1);
});


test('Test_BuildSelectedAnimalKey_TestExplicitId_ExpectPreferred', () => {
   const id = 'Custom-Id';
   const animal = {
      id,
      species: AFRICAN_LION,
      exhibit: AFRICA_SAVANNA,
   };

   const key = RegionStore.buildSelectedAnimalKey(animal);

   assert.equal(key, id.toLowerCase());
});


test('Test_ParseAnimalWireKey_TestSpeciesExhibitEnclosure_ExpectSplit', () => {
   const species = TestPlaces.animals.MASAI_GIRAFFE;
   const exhibit = AFRICA_SAVANNA;
   const enclosureName = TestPlaces.exhibits.GIRAFFE_HOUSE;
   const wireKey = [species, exhibit, enclosureName].join(ScheduleItemKeySeparator.VALUE);

   const parsed = RegionStore.parseAnimalWireKey(wireKey);

   assert.equal(parsed.species, species);
   assert.equal(parsed.exhibit, exhibit);
   assert.equal(parsed.enclosure_name, enclosureName);
});


test('Test_ParseAnimalWireKey_TestSpeciesAndExhibit_ExpectSplit', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const wireKey = [species, exhibit].join(ScheduleItemKeySeparator.VALUE);

   const parsed = RegionStore.parseAnimalWireKey(wireKey);

   assert.equal(parsed.species, species);
   assert.equal(parsed.exhibit, exhibit);
});


test('Test_BuildSelectedAnimalKeyFromWire_TestWireKey_ExpectNormalized', () => {
   const species = AFRICAN_PENGUIN;
   const exhibit = AFRICA_SAVANNA;
   const enclosureName = TestPlaces.enclosures.OUTDOOR;
   const wireKey = [species, exhibit, enclosureName].join(ScheduleItemKeySeparator.VALUE);

   const key = RegionStore.buildSelectedAnimalKeyFromWire(wireKey);

   assert.equal(
      key,
      AnimalIdentity.buildAnimalIdentityStorageKey({
         species,
         exhibit,
         enclosure_name: enclosureName,
      })
   );
});


test('Test_NormalizeSelectedAnimal_TestSpeciesAndExhibit_ExpectSynthesizedId', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const animal = { species, exhibit };

   const normalized = RegionStore.normalizeSelectedAnimal(animal);

   assert.equal(normalized.id, [species, exhibit].join(ScheduleItemKeySeparator.VALUE));
   assert.equal(normalized.imageSrc, null);
});


test('Test_MergeAnimals_TestDuplicates_ExpectDedupedByKey', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const penguin = { species: AFRICAN_PENGUIN, exhibit: AFRICA_SAVANNA };

   const merged = RegionStore.mergeAnimals([lion], [lion, penguin]);

   assert.deepEqual(
      merged.map((animal) => animal.species).sort(),
      [lion.species, penguin.species].sort()
   );
});


test('Test_ShouldHideDuplicateSingleExhibit_TestMirrorRegionName_ExpectHidden', () => {
   const name = 'Americas';
   const region = { name, exhibits: [name] };

   const hidden = RegionStore.shouldHideDuplicateSingleExhibit(region);

   assert.equal(hidden, true);
});


test('Test_ShouldHideDuplicateSingleExhibit_TestMultipleExhibits_ExpectVisible', () => {
   const region = {
      name: 'Africa',
      exhibits: [AFRICA_SAVANNA, AFRICA_RAINFOREST],
   };

   const hidden = RegionStore.shouldHideDuplicateSingleExhibit(region);

   assert.equal(hidden, false);
});


test('Test_SelectedExhibitsNeedAnimalRebuild_TestEmptyAnimals_ExpectTrue', () => {
   const exhibit = AFRICA_SAVANNA;
   const selectedExhibits = new Set([exhibit]);

   const needsRebuild = RegionStore.selectedExhibitsNeedAnimalRebuild(selectedExhibits, []);

   assert.equal(needsRebuild, true);
});


test('Test_SelectedExhibitsNeedAnimalRebuild_TestCoveredExhibit_ExpectFalse', () => {
   const exhibit = AFRICA_SAVANNA;
   const selectedExhibits = new Set([exhibit]);
   const animals = [{ species: AFRICAN_LION, exhibit }];

   const needsRebuild = RegionStore.selectedExhibitsNeedAnimalRebuild(selectedExhibits, animals);

   assert.equal(needsRebuild, false);
});


test('Test_SelectedExhibitsNeedAnimalRebuild_TestMissingExhibit_ExpectTrue', () => {
   const savanna = AFRICA_SAVANNA;
   const eurasia = EURASIA_WILDS;
   const selectedExhibits = new Set([savanna, eurasia]);
   const animals = [{ species: AFRICAN_LION, exhibit: savanna }];

   const needsRebuild = RegionStore.selectedExhibitsNeedAnimalRebuild(selectedExhibits, animals);

   assert.equal(needsRebuild, true);
});


test('Test_DraftAnimalsCoverCatalogAnimals_TestFullCoverage_ExpectTrue', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const cattle = { species: WATUSI_CATTLE, exhibit: AFRICA_SAVANNA };
   const draft = [lion, cattle];
   const catalog = [lion, cattle];

   const covers = RegionStore.draftAnimalsCoverCatalogAnimals(draft, catalog);

   assert.equal(covers, true);
});


test('Test_DraftAnimalsCoverCatalogAnimals_TestMissingCatalogAnimal_ExpectFalse', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };
   const cattle = { species: WATUSI_CATTLE, exhibit: AFRICA_SAVANNA };
   const catalog = [lion, cattle];

   const covers = RegionStore.draftAnimalsCoverCatalogAnimals([lion], catalog);

   assert.equal(covers, false);
});


test('Test_DraftAnimalsCoverCatalogAnimals_TestEmptyCatalog_ExpectTrue', () => {
   const lion = { species: AFRICAN_LION, exhibit: AFRICA_SAVANNA };

   const covers = RegionStore.draftAnimalsCoverCatalogAnimals([lion], []);

   assert.equal(covers, true);
});


test('Test_CreateEmptyRegion_TestDefaults_ExpectEmptyNameAndExhibits', () => {
   const region = RegionStore.createEmptyRegion();

   assert.equal(region.name, '');
   assert.deepEqual(region.exhibits, []);
});


test('Test_NormalizeRegion_TestWhitespace_ExpectTrimmed', () => {
   const name = 'Africa';
   const exhibit = AFRICA_SAVANNA;
   const region = { name: `  ${name}  `, exhibits: [` ${exhibit} `, ''] };

   const normalized = RegionStore.normalizeRegion(region);

   assert.equal(normalized.name, name);
   assert.deepEqual(normalized.exhibits, [exhibit]);
});


test('Test_NormalizeRegions_TestBlankName_ExpectOmitted', () => {
   const name = 'Africa';
   const exhibit = AFRICA_SAVANNA;
   const regions = [
      { name: `  ${name}  `, exhibits: [exhibit] },
      { name: '   ', exhibits: ['Ignored'] },
   ];

   const normalized = RegionStore.normalizeRegions(regions);

   assert.equal(normalized.at(Position.FIRST).name, name);
   assert.deepEqual(normalized.at(Position.FIRST).exhibits, [exhibit]);
   assert.equal(normalized.length, 1);
});


test('Test_NormalizeSelectedAnimal_TestNull_ExpectNull', () => {
   const animal = null;

   const normalized = RegionStore.normalizeSelectedAnimal(animal);

   assert.equal(normalized, null);
});


test('Test_NormalizeSelectedAnimal_TestString_ExpectNull', () => {
   const animal = 'lion';

   const normalized = RegionStore.normalizeSelectedAnimal(animal);

   assert.equal(normalized, null);
});


test('Test_NormalizeSelectedAnimal_TestMissingSpecies_ExpectNull', () => {
   const animal = { exhibit: 'Africa' };

   const normalized = RegionStore.normalizeSelectedAnimal(animal);

   assert.equal(normalized, null);
});


test('Test_MakeSelectedAnimal_TestFields_ExpectStored', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   const enclosureName = 'Overlook';
   const imageSrc = '../images/lion.png';
   const animal = {
      species,
      exhibit,
      enclosure_name: enclosureName,
      imageSrc: ` ${imageSrc} `,
   };

   const selected = RegionStore.makeSelectedAnimal(animal);

   assert.equal(selected.species, species);
   assert.equal(selected.exhibit, exhibit);
   assert.equal(selected.enclosure_name, enclosureName);
   assert.equal(selected.imageSrc, imageSrc);
   assert.equal(
      selected.id,
      [species, exhibit, enclosureName].join(ScheduleItemKeySeparator.VALUE)
   );
});


test('Test_BuildSelectedAnimalKey_TestNull_ExpectEmpty', () => {
   const animal = null;

   const key = RegionStore.buildSelectedAnimalKey(animal);

   assert.equal(key, '');
});


test('Test_ParseAnimalWireKey_TestEmpty_ExpectNull', () => {
   const wireKey = '';

   const parsed = RegionStore.parseAnimalWireKey(wireKey);

   assert.equal(parsed, null);
});


test('Test_ParseAnimalWireKey_TestMissingSpecies_ExpectNull', () => {
   const exhibit = 'Africa';
   const wireKey = `${ScheduleItemKeySeparator.VALUE}${exhibit}`;

   const parsed = RegionStore.parseAnimalWireKey(wireKey);

   assert.equal(parsed, null);
});


test('Test_IsRegionFullySelected_TestAllExhibits_ExpectTrue', () => {
   const name = 'Africa';
   const savanna = AFRICA_SAVANNA;
   const rainforest = AFRICA_RAINFOREST;
   const region = { name, exhibits: [savanna, rainforest] };
   const selectedExhibits = new Set([savanna, rainforest]);

   const isSelected = RegionStore.isRegionFullySelected(region, selectedExhibits);

   assert.equal(isSelected, true);
});


test('Test_IsRegionFullySelected_TestEmptyExhibits_ExpectFalse', () => {
   const region = { name: 'Empty', exhibits: [] };
   const selectedExhibits = new Set([AFRICA_SAVANNA]);

   const isSelected = RegionStore.isRegionFullySelected(region, selectedExhibits);

   assert.equal(isSelected, false);
});


test('Test_SyncRegionSelection_TestFullySelected_ExpectRegionAdded', () => {
   const name = 'Africa';
   const savanna = AFRICA_SAVANNA;
   const rainforest = AFRICA_RAINFOREST;
   const region = { name, exhibits: [savanna, rainforest] };
   const selectedRegionNames = new Set();
   const selectedExhibits = new Set([savanna, rainforest]);

   RegionStore.syncRegionSelection(region, selectedRegionNames, selectedExhibits);

   assert.equal(selectedRegionNames.has(name), true);
});


test('Test_SyncRegionSelection_TestPartial_ExpectRegionRemoved', () => {
   const name = 'Africa';
   const savanna = AFRICA_SAVANNA;
   const rainforest = AFRICA_RAINFOREST;
   const region = { name, exhibits: [savanna, rainforest] };
   const selectedRegionNames = new Set([name]);

   RegionStore.syncRegionSelection(region, selectedRegionNames, new Set([savanna]));

   assert.equal(selectedRegionNames.has(name), false);
});


test('Test_SyncRegionSelection_TestEmptyName_ExpectNoOp', () => {
   const selectedRegionNames = new Set();
   const selectedExhibits = new Set([AFRICA_SAVANNA]);

   RegionStore.syncRegionSelection(
      { name: '', exhibits: [] },
      selectedRegionNames,
      selectedExhibits
   );

   assert.equal(selectedRegionNames.size, 0);
});


test('Test_SelectedExhibitsNeedAnimalRebuild_TestEmpty_ExpectFalse', () => {
   const needsRebuild = RegionStore.selectedExhibitsNeedAnimalRebuild(new Set(), []);

   assert.equal(needsRebuild, false);
});


test('Test_BuildSelectedAnimalKey_TestMissingId_ExpectIdentityKey', () => {
   const originalNormalize = RegionStore.normalizeSelectedAnimal;
   const species = AFRICAN_LION;
   const exhibit = AFRICA_SAVANNA;
   RegionStore.normalizeSelectedAnimal = () => ({
      species,
      exhibit,
      id: '',
   });

   using cleanup = deferCleanup(() => {
      RegionStore.normalizeSelectedAnimal = originalNormalize;
   });

   const key = RegionStore.buildSelectedAnimalKey({ species });

   assert.equal(
      key,
      AnimalIdentity.buildAnimalIdentityStorageKey({
         species,
         exhibit,
      })
   );
});
