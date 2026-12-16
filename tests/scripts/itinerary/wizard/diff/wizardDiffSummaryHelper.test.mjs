import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { WizardDiffSummaryHelper } from '../../../../../scripts/itinerary/wizard/diff/wizardDiffSummaryHelper.js';


test('Test_HasItems_TestNonEmpty_ExpectTrue', () => {
   const items = [TestPlaces.animals.AFRICAN_LION];

   const hasItems = WizardDiffSummaryHelper.hasItems(items);

   assert.equal(hasItems, true);
});


test('Test_HasItems_TestEmpty_ExpectFalse', () => {
   const items = [];

   const hasItems = WizardDiffSummaryHelper.hasItems(items);

   assert.equal(hasItems, false);
});


test('Test_HasItems_TestNull_ExpectFalse', () => {
   const items = null;

   const hasItems = WizardDiffSummaryHelper.hasItems(items);

   assert.equal(hasItems, false);
});
