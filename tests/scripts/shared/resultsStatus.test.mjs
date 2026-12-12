import assert from 'node:assert/strict';
import test from 'node:test';

import { ResultsStatus } from '../../../scripts/shared/resultsStatus.js';
import { Strings } from '../../../scripts/strings.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _makeResultsWithStatus() {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const resultsEl = createDomNode('div', 'animal-search-results');
   const statusEl = createDomNode('div', 'results-status');

   bodyEl.append(resultsEl, statusEl);

   return { resultsEl, statusEl };
}


test('Test_BuildText_TestCounts_ExpectMatchingStringKey', () => {
   const manyCount = 3;

   assert.equal(
      ResultsStatus.buildText(0),
      Strings.itinerary.selectors.noResultsStatus
   );
   assert.equal(
      ResultsStatus.buildText(1),
      Strings.itinerary.selectors.oneResultStatus
   );
   assert.equal(
      ResultsStatus.buildText(manyCount),
      Strings.itinerary.selectors.resultsStatus.replace('{count}', String(manyCount))
   );
});


test('Test_Update_TestCounts_ExpectStatusText', () => {
   const { resultsEl, statusEl } = _makeResultsWithStatus();
   const manyCount = 4;

   ResultsStatus.update(resultsEl, manyCount);

   assert.equal(statusEl.textContent, ResultsStatus.buildText(manyCount));

   ResultsStatus.update(resultsEl, 1);

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.oneResultStatus);

   ResultsStatus.update(resultsEl, 0);

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.noResultsStatus);
});


test('Test_Clear_TestStatusText_ExpectEmpty', () => {
   const { resultsEl, statusEl } = _makeResultsWithStatus();

   ResultsStatus.update(resultsEl, 2);
   ResultsStatus.clear(resultsEl);

   assert.equal(statusEl.textContent, '');
});


test('Test_Update_TestNoParent_ExpectNoOp', () => {
   const resultsEl = createDomNode('div', 'animal-search-results');

   ResultsStatus.update(resultsEl, 2);

   assert.equal(resultsEl.textContent, '');
});


test('Test_Update_TestParentWithoutStatus_ExpectNoOp', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const resultsEl = createDomNode('div', 'animal-search-results');

   bodyEl.append(resultsEl);

   ResultsStatus.update(resultsEl, 2);

   assert.equal(bodyEl.textContent, '');
});
