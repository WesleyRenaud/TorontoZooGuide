import assert from 'node:assert/strict';
import test from 'node:test';

import { ListView } from '../../../scripts/animals/listView.js';
import { AssetKeyNormalizer } from '../../../scripts/assets/assetKeyNormalizer.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { Strings } from '../../../scripts/strings.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createListEl() {
   const listEl = document.createElement('div');
   Object.defineProperty(listEl, 'innerHTML', {
      configurable: true,
      get() {
         return listEl.children.length ? 'non-empty' : '';
      },
      set(value) {
         if (value === '') {
            listEl.replaceChildren();
         }
      },
   });
   listEl.scrollTop = 0;
   return listEl;
}


function _imageEl(buttonEl) {
   return [...buttonEl.children].find((child) => String(child.tagName).toLowerCase() === 'img');
}


function _imageSrc(buttonEl) {
   const imageEl = _imageEl(buttonEl);
   if (!imageEl) {
      return null;
   }
   return imageEl.src;
}


function _imageAlt(buttonEl) {
   const imageEl = _imageEl(buttonEl);
   if (!imageEl) {
      return null;
   }
   return imageEl.getAttribute('alt');
}


function _installNormalizeStub() {
   const originalNormalize = AssetKeyNormalizer.normalize;
   AssetKeyNormalizer.normalize = (value) => String(value).toLowerCase().replace(/\s+/g, '-');
   return originalNormalize;
}


test('Test_CreateAnimalsListView_TestRenderRegions_ExpectButtons', () => {
   const originalNormalize = _installNormalizeStub();
   const region = { name: 'Africa' };
   const regionSelected = [];

   using cleanup = deferCleanup(() => {
      AssetKeyNormalizer.normalize = originalNormalize;
   });

   const listEl = _createListEl();
   const view = ListView.createAnimalsListView({ listEl });

   view.renderRegions(
      [region],
      { onRegionSelected: (selected) => { regionSelected.push(selected); } }
   );
   const button = listEl.children.at(Position.FIRST);
   button.listeners.click();

   assert.equal(listEl.children.length, Position.SECOND);
   assert.equal(button.textContent, region.name);
   assert.equal(_imageSrc(button), `../images/details/regions/${AssetKeyNormalizer.normalize(region.name)}.png`);
   assert.equal(_imageAlt(button), '');
   assert.deepEqual(regionSelected, [region]);
});


test('Test_CreateAnimalsListView_TestRenderExhibits_ExpectBackAndExhibit', () => {
   const originalNormalize = _installNormalizeStub();
   const regionName = 'Africa';
   const exhibit = 'Savanna';
   const exhibitSelected = [];
   let backCalls = Position.FIRST;

   using cleanup = deferCleanup(() => {
      AssetKeyNormalizer.normalize = originalNormalize;
   });

   const listEl = _createListEl();
   const view = ListView.createAnimalsListView({ listEl });

   view.renderExhibits(
      regionName,
      [exhibit],
      {
         onBack: () => { backCalls += 1; },
         onExhibitSelected: (selected) => { exhibitSelected.push(selected); },
      }
   );
   const backButton = listEl.children.at(Position.FIRST);
   const exhibitButton = listEl.children.at(Position.SECOND);
   backButton.listeners.click();
   exhibitButton.listeners.click();

   assert.equal(backButton.textContent, Strings.animalsPage.back);
   assert.ok(backButton.classList.contains('back-button'));
   assert.equal(_imageEl(backButton), undefined);
   assert.equal(_imageAlt(exhibitButton), '');
   assert.equal(backCalls, Position.SECOND);
   assert.deepEqual(exhibitSelected, [exhibit]);
});


test('Test_CreateAnimalsListView_TestRenderAnimals_ExpectAnimalButton', () => {
   const originalNormalize = _installNormalizeStub();
   const regionName = 'Africa';
   const exhibit = 'Savanna';
   const animal = 'Lion';
   const animalSelected = [];

   using cleanup = deferCleanup(() => {
      AssetKeyNormalizer.normalize = originalNormalize;
   });

   const listEl = _createListEl();
   const view = ListView.createAnimalsListView({ listEl });

   view.renderAnimals(
      regionName,
      exhibit,
      [animal],
      {
         onBack: () => {},
         onAnimalSelected: (selected) => { animalSelected.push(selected); },
      }
   );
   const animalButton = listEl.children.at(Position.SECOND);
   animalButton.listeners.click();

   assert.equal(
      _imageSrc(animalButton),
      `../images/icons/animals/${AssetKeyNormalizer.normalize(exhibit)}/${AssetKeyNormalizer.normalize(animal)}/${AssetKeyNormalizer.normalize(animal)}.png`
   );
   assert.equal(_imageAlt(animalButton), '');
   assert.deepEqual(animalSelected, [animal]);
});


test('Test_CreateAnimalsListView_TestClear_ExpectEmpty', () => {
   const originalNormalize = _installNormalizeStub();

   using cleanup = deferCleanup(() => {
      AssetKeyNormalizer.normalize = originalNormalize;
   });

   const listEl = _createListEl();
   const view = ListView.createAnimalsListView({ listEl });
   view.renderRegions([{ name: 'Africa' }], { onRegionSelected: () => {} });

   view.clear();

   assert.equal(listEl.children.length, 0);
   assert.equal(listEl.scrollTop, 0);
});
