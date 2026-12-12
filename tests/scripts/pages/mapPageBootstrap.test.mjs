import assert from 'node:assert/strict';
import test from 'node:test';

import { MapPageBootstrap } from '../../../scripts/pages/mapPageBootstrap.js';
import { ResultsStatus } from '../../../scripts/shared/resultsStatus.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_ClearAnimalSearchResults_TestResultsAndStatus_ExpectCleared', () => {
   const bodyEl = createDomNode('div', 'side-panel-body');
   const resultsEl = createDomNode('div', 'animal-search-results');
   const statusEl = createDomNode('div', 'results-status');

   bodyEl.append(resultsEl, statusEl);
   resultsEl.appendChild(createDomNode('div', 'animal-result'));
   ResultsStatus.update(resultsEl, 1);

   MapPageBootstrap.clearAnimalSearchResults(resultsEl);

   assert.equal(resultsEl.children.length, 0);
   assert.equal(statusEl.textContent, '');
});


test('Test_ClearAnimalSearchResults_TestMissingResults_ExpectNoOp', () => {
   MapPageBootstrap.clearAnimalSearchResults(null);
});
