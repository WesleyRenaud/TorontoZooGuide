import assert from 'node:assert/strict';
import test from 'node:test';

import { AnimalSelectorModel } from '../../../../../scripts/itinerary/selectors/animalSelector/animalSelectorModel.js';
import { AnimalSelectorRendererHelper } from '../../../../../scripts/itinerary/selectors/animalSelector/animalSelectorRendererHelper.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { Strings } from '../../../../../scripts/strings.js';


function _installCreateElementNS() {
   document.createElementNS = (ns, tagName) => {
      const node = document.createElement(tagName);
      node.namespaceURI = ns;
      return node;
   };
}

installDomTestHooks({
   before() {
      document.createElementNS = (ns, tagName) => {
         const node = document.createElement(tagName);
         node.namespaceURI = ns;
         return node;
      };
   },
});


test('Test_CreateLikelihoodWarning_TestEmpty_ExpectNull', () => {
   const level = '';

   const warning = AnimalSelectorRendererHelper.createLikelihoodWarning(level);

   assert.equal(warning, null);
});


test('Test_CreateLikelihoodWarning_TestLow_ExpectLowHint', () => {
   const level = AnimalSelectorModel.LOW_LIKELIHOOD_LEVEL;

   const warning = AnimalSelectorRendererHelper.createLikelihoodWarning(level);

   const icon = warning.querySelector('svg');

   assert.equal(warning.className, `itin-likelihood-warning ${level}`);
   assert.equal(warning.title, Strings.itinerary.selectors.lowVisibilityHint);
   assert.equal(warning.getAttribute('tabindex'), null);
   assert.equal(warning.getAttribute('role'), 'img');
   assert.equal(warning.getAttribute('aria-label'), Strings.itinerary.selectors.lowVisibilityHint);
   assert.equal(icon.getAttribute('aria-hidden'), 'true');
});


test('Test_CreateLikelihoodWarning_TestMedium_ExpectOffDisplayTitle', () => {
   const level = AnimalSelectorModel.MEDIUM_LIKELIHOOD_LEVEL;

   const warning = AnimalSelectorRendererHelper.createLikelihoodWarning(level);

   assert.equal(warning.title, Strings.itinerary.confirmation.animalMayBeOffDisplay);
   assert.equal(warning.getAttribute('aria-label'), Strings.itinerary.confirmation.animalMayBeOffDisplay);
});
