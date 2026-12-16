import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItemView } from '../../../../scripts/itinerary/panel/components/itemView.js';
import { RowBuilder } from '../../../../scripts/itinerary/panel/rowBuilder.js';
import { RowPresenter } from '../../../../scripts/itinerary/panel/rowPresenter.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;

installDomTestHooks();


test('Test_BuildUniqueAnimals_TestDuplicates_ExpectMergedLikelihood', () => {
   const species = TestPlaces.animals.AFRICAN_LION;
   const exhibit = 'Savanna';
   const firstLikelihood = 40;
   const secondLikelihood = 80;
   const animals = [
      { species, exhibit, likelihood: firstLikelihood },
      { species, exhibit, likelihood: secondLikelihood },
      { species: TestPlaces.animals.AMUR_TIGER, exhibit: 'Eurasia', likelihood: 50 },
   ];

   const unique = RowBuilder.buildUniqueAnimals(animals);

   const lion = unique.find((animal) => animal.species === species);

   assert.equal(unique.length, animals.length - 1);
   assert.equal(lion.likelihood, Math.max(firstLikelihood, secondLikelihood));
});


test('Test_BuildRows_TestNormalizeAndProps_ExpectItemRows', () => {
   const original = ItemView.makeItemRow;
   const name = CONSERVATION_CAROUSEL;
   ItemView.makeItemRow = (props) => ({ props });

   using cleanup = deferCleanup(() => {
      ItemView.makeItemRow = original;
   });

   const rows = RowBuilder.buildRows(
      [{ name }],
      {
         normalizeItem: (item) => ({ ...item, normalized: true }),
         buildRowProps: (item) => ({ title: item.name, normalized: item.normalized }),
      }
   );

   assert.deepEqual(rows, [{ props: { title: name, normalized: true } }]);
});


test('Test_BuildNamedRows_TestImageAndMeta_ExpectRowProps', () => {
   const original = ItemView.makeItemRow;
   const name = CONSERVATION_CAROUSEL;
   const region = 'Americas';
   const imageDirectory = 'attractions';
   const alertLine = 'Alert';
   ItemView.makeItemRow = (props) => props;

   using cleanup = deferCleanup(() => {
      ItemView.makeItemRow = original;
   });

   const rows = RowBuilder.buildNamedRows(
      [{ name, region }],
      {
         normalizeItem: (item) => item,
         defaultName: 'Attraction',
         imageDirectory,
         getName: (item) => item.name,
         getMetaLines: (item) => [`Region: ${item.region}`],
         getAlertLine: () => alertLine,
      }
   );
   const row = rows.at(Position.FIRST);

   assert.equal(row.name, name);
   assert.equal(row.imageSrc, RowPresenter.buildImageSrc(imageDirectory, name));
   assert.deepEqual(row.metaLines, [`Region: ${region}`]);
   assert.equal(row.alertLine, alertLine);
});
