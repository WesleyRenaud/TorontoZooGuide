import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SpeciesOverlayBuilder } from '../../../scripts/overlays/speciesOverlayBuilder.js';
import { SpeciesOverlayView } from '../../../scripts/overlays/speciesOverlayView.js';
import { Strings } from '../../../scripts/strings.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const AFRICAN_SAVANNA = 'African Savanna';
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;

installDomTestHooks();


test('Test_ResolveOverlayElements_TestMissing_ExpectNulls', () => {
   const parts = SpeciesOverlayBuilder.resolveOverlayElements();

   assert.deepEqual(parts, {
      overlay: null,
      card: null,
      content: null,
      closeButton: null,
   });
});


test('Test_ResolveOverlayElements_TestPresent_ExpectParts', () => {
   const overlay = document.createElement('div');
   overlay.id = 'speciesOverlay';
   const content = document.createElement('div');
   content.className = 'species-overlay-content';
   const closeButton = document.createElement('button');
   closeButton.className = 'species-close';
   overlay.append(content, closeButton);
   const originalGet = document.getElementById;
   document.getElementById = (id) => (id === overlay.id ? overlay : null);

   using cleanup = deferCleanup(() => {
      document.getElementById = originalGet;
   });

   const parts = SpeciesOverlayBuilder.resolveOverlayElements();

   assert.equal(parts.overlay, overlay);
   assert.equal(parts.content, content);
   assert.equal(parts.closeButton, closeButton);
});


test('Test_FindLinkedAnimalIndex_TestMatch_ExpectIndex', () => {
   const africanLion = { species: AFRICAN_LION, exhibit: AFRICAN_SAVANNA };
   const amurTiger = { species: AMUR_TIGER, exhibit: 'Eurasia' };
   const linkedAnimals = [africanLion, amurTiger];

   const index = SpeciesOverlayBuilder.findLinkedAnimalIndex(linkedAnimals, amurTiger);

   assert.equal(index, Position.SECOND);
});


test('Test_FindLinkedAnimalIndex_TestMissing_ExpectLast', () => {
   const linkedAnimals = [
      { species: AFRICAN_LION, exhibit: AFRICAN_SAVANNA },
      { species: AMUR_TIGER, exhibit: 'Eurasia' },
   ];

   const index = SpeciesOverlayBuilder.findLinkedAnimalIndex(linkedAnimals, {
      species: 'Giraffe',
      exhibit: AFRICAN_SAVANNA,
   });

   assert.equal(index, Position.LAST);
});


test('Test_CreateNavButton_TestClick_ExpectHandler', () => {
   const clicks = [];
   const label = 'Next';
   const symbol = '>';

   const button = SpeciesOverlayBuilder.createNavButton({
      className: 'nav',
      label,
      symbol,
      onClick: () => {
         clicks.push(true);
      },
   });
   button.listeners.click({ stopPropagation() {} });

   assert.equal(button.getAttribute('aria-label'), label);
   assert.equal(button.textContent, symbol);
   assert.deepEqual(clicks, [true]);
});


test('Test_CreateOverlayHeader_TestSingleAnimal_ExpectEmptyHeader', () => {
   const header = SpeciesOverlayBuilder.createOverlayHeader({
      linkedAnimals: [{ species: AFRICAN_LION }],
      index: Position.FIRST,
      onNavigate: () => {},
   });

   assert.equal(header.className, 'species-overlay-header');
   assert.equal(header.children.length, Position.FIRST);
});


test('Test_CreateOverlayHeader_TestMultipleAnimals_ExpectNav', () => {
   const navigations = [];
   const linkedAnimals = [{ species: AFRICAN_LION }, { species: AMUR_TIGER }];

   const header = SpeciesOverlayBuilder.createOverlayHeader({
      linkedAnimals,
      index: Position.FIRST,
      onNavigate: (delta) => {
         navigations.push(delta);
      },
   });
   header.querySelector('.species-overlay-nav-next').listeners.click({ stopPropagation() {} });

   assert.match(header.textContent, new RegExp(Strings.common.animalPosition(1, linkedAnimals.length)));
   assert.deepEqual(navigations, [Position.SECOND]);
});


test('Test_CreateOverlayScrollContent_TestAnimal_ExpectScroll', () => {
   const original = SpeciesOverlayView.buildSpeciesContent;
   SpeciesOverlayView.buildSpeciesContent = () => {
      const node = document.createElement('div');
      node.className = 'species-content';
      return node;
   };

   using cleanup = deferCleanup(() => {
      SpeciesOverlayView.buildSpeciesContent = original;
   });

   const scroll = SpeciesOverlayBuilder.createOverlayScrollContent({ species: AFRICAN_LION });

   assert.equal(scroll.className, 'species-overlay-scroll');
   assert.equal(scroll.children.at(Position.FIRST).className, 'species-content');
});
