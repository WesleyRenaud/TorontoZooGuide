import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { AnimalDetailViewBuilder } from '../../../scripts/animals/animalDetailViewBuilder.js';
import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { AssetKeyNormalizer } from '../../../scripts/assets/assetKeyNormalizer.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { Strings } from '../../../scripts/strings.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_SAVANNA = 'African Savanna';

installDomTestHooks();


function _installNavigation({ reachable }) {
   const hrefs = [];
   const failures = [];
   const originalLocation = window.location;
   const originalFetch = globalThis.fetch;
   const originalReportFailure = ConnectionStatus.reportFailure;

   Object.defineProperty(window, 'location', {
      configurable: true,
      value: {
         get href() {
            return 'https://example.test/animals.html';
         },
         set href(value) {
            hrefs.push(value);
         },
      },
   });
   globalThis.fetch = () => (
      reachable
         ? Promise.resolve({ ok: true })
         : Promise.reject(new TypeError('Failed to fetch'))
   );
   ConnectionStatus.reportFailure = () => {
      failures.push(true);
   };

   const cleanup = deferCleanup(() => {
      Object.defineProperty(window, 'location', {
         configurable: true,
         value: originalLocation,
      });
      globalThis.fetch = originalFetch;
      ConnectionStatus.reportFailure = originalReportFailure;
   });

   return { cleanup, hrefs, failures };
}


async function _clickViewOnMap() {
   const button = AnimalDetailViewBuilder.buildViewOnMapButton(
      { species: AFRICAN_LION, exhibit: 'Savanna' },
      AFRICAN_SAVANNA
   );
   button.listeners.click();
   await new Promise((resolve) => setImmediate(resolve));
}


test('Test_BuildBackButton_TestClick_ExpectCallback', () => {
   const clicks = [];

   const button = AnimalDetailViewBuilder.buildBackButton(() => { clicks.push(true); });
   button.listeners.click();

   assert.equal(button.className, 'animal-info-back-button');
   assert.equal(button.textContent, Strings.animalsPage.backWithArrow);
   assert.deepEqual(clicks, [true]);
});


test('Test_BuildDetailSection_TestBlank_ExpectNull', () => {
   const title = 'Habitat';
   const value = '  ';

   const section = AnimalDetailViewBuilder.buildDetailSection(title, value);

   assert.equal(section, null);
});


test('Test_BuildTextElement_TestEmpty_ExpectNull', () => {
   const tagName = 'h2';
   const className = 'name';
   const text = '';

   const element = AnimalDetailViewBuilder.buildTextElement(tagName, className, text);

   assert.equal(element, null);
});


test('Test_BuildDetailSection_TestValue_ExpectSection', () => {
   const title = 'Habitat';
   const value = 'Savanna';

   const section = AnimalDetailViewBuilder.buildDetailSection(title, value);

   assert.match(section.textContent, new RegExp(`${title}:`));
   assert.match(section.textContent, new RegExp(value));
});


test('Test_BuildDetailSection_TestValue_ExpectHeadingElement', () => {
   const section = AnimalDetailViewBuilder.buildDetailSection('Habitat', 'Savanna');

   assert.equal(section.children[Position.FIRST].tagName.toLowerCase(), 'h3');
});


test('Test_BuildAnimalImage_TestMissingExhibit_ExpectNull', () => {
   const animal = { species: 'Lion' };

   const image = AnimalDetailViewBuilder.buildAnimalImage(animal);

   assert.equal(image, null);
});


test('Test_BuildAnimalImage_TestAnimal_ExpectSrc', () => {
   const species = AFRICAN_LION;
   const exhibit = AFRICAN_SAVANNA;

   const image = AnimalDetailViewBuilder.buildAnimalImage({
      species,
      exhibit,
   });

   assert.match(
      image.src,
      new RegExp(`${AssetKeyNormalizer.normalize(exhibit)}/${AssetKeyNormalizer.normalize(species)}\\.png`)
   );
   assert.equal(image.alt, species);
});


test('Test_BuildViewOnMapButton_TestClick_ExpectNavigation', async () => {
   const page = _installNavigation({ reachable: true });
   using cleanup = page.cleanup;

   await _clickViewOnMap();
   const href = page.hrefs.at(Position.FIRST);

   const query = new URL(href).searchParams;

   assert.equal(page.hrefs.length, Position.SECOND);
   assert.match(href, /map\.html/);
   assert.equal(query.get('focus'), AFRICAN_LION);
   assert.equal(query.get('exhibit'), AFRICAN_SAVANNA);
});


test('Test_BuildViewOnMapButton_TestServerUnreachable_ExpectStayAndToast', async () => {
   const page = _installNavigation({ reachable: false });
   using cleanup = page.cleanup;

   await _clickViewOnMap();

   assert.deepEqual(page.hrefs, []);
   assert.equal(page.failures.length, 1);
});


test('Test_BuildAnimalDetailContent_TestAnimal_ExpectFragmentChildren', () => {
   const exhibit = AFRICAN_SAVANNA;

   const fragment = AnimalDetailViewBuilder.buildAnimalDetailContent({
      species: AFRICAN_LION,
      latin_name: 'Panthera leo',
      exhibit,
      habitat: 'Grassland',
      habitat_and_range: 'Africa',
      identification: 'Mane',
   }, { exhibitName: exhibit });

   const minChildren = 4;

   assert.ok(fragment.children.length >= minChildren);
   assert.match(fragment.textContent, new RegExp(Strings.format.labelWithColon('Identification')));
   assert.match(fragment.textContent, /Habitat And Range:/);
});
