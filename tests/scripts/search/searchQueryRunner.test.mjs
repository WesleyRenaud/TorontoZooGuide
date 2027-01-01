import assert from 'node:assert/strict';
import test from 'node:test';
import { setImmediate } from 'node:timers/promises';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { SearchClient } from '../../../scripts/api/searchClient.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { SearchBuilder } from '../../../scripts/search/searchBuilder.js';
import { SearchQueryRunner } from '../../../scripts/search/searchQueryRunner.js';
import { ResultsStatus } from '../../../scripts/shared/resultsStatus.js';
import { SearchResultsRenderer } from '../../../scripts/search/searchResultsRenderer.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


const TIGER_QUERY = 'tiger';
const LION_QUERY = 'lion';
const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const FAILED_TO_FETCH = 'Failed to fetch';
const ONLINE = 'online';


function _createSearchWithFailureControl() {
   const state = { fails: false, pending: null };
   SearchClient.searchZoo = async (request) => {
      if (state.pending) {
         return state.pending;
      }

      if (state.fails) {
         throw new TypeError(FAILED_TO_FETCH);
      }

      const species = request.query === TIGER_QUERY ? AMUR_TIGER : AFRICAN_LION;
      return SearchClient.normalizeSearchResponse({ animals: [{ species, name: species }] });
   };

   const inputEl = document.createElement('input');
   const resultsEl = document.createElement('div');
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl,
      getIncludeFlags: () => ({}),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: SearchQueryRunner.logSearchError,
   });

   return { state, inputEl, resultsEl, runSearch };
}


function _createReconnectSearch() {
   const originalSearch = SearchClient.searchZoo;
   const state = {
      fails: false,
      pending: null,
      includeAnimals: true,
      requests: [],
   };
   const listeners = new Map();

   window.addEventListener = (type, handler) => {
      listeners.set(type, handler);
   };
   window.removeEventListener = (type) => {
      listeners.delete(type);
   };

   OfflineRecovery.pendingTasks.clear();

   const cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      OfflineRecovery.pendingTasks.clear();
   });

   SearchClient.searchZoo = async (request) => {
      state.requests.push(request);

      if (state.pending) {
         return state.pending;
      }

      if (state.fails) {
         throw new TypeError(FAILED_TO_FETCH);
      }

      const species = request.query === TIGER_QUERY ? AMUR_TIGER : AFRICAN_LION;
      const animals = request.includeAnimals ? [{ species, name: species }] : [];

      return SearchClient.normalizeSearchResponse({ animals });
   };

   const inputEl = document.createElement('input');
   const resultsEl = document.createElement('div');
   const errors = [];
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl,
      getIncludeFlags: () => ({ includeAnimals: state.includeAnimals }),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: (error) => errors.push(error),
   });

   const reconnect = () => {
      state.fails = false;
      listeners.get(ONLINE)?.();
   };

   return { state, inputEl, resultsEl, errors, runSearch, reconnect, cleanup };
}


test('Test_CreateNoopSearch_TestRefresh_ExpectNoop', () => {
   const noop = SearchQueryRunner.createNoopSearch();

   noop.refresh();

   assert.equal(typeof noop.refresh, 'function');
});


test('Test_Debounce_TestDelay_ExpectSingleCall', async () => {
   const calls = [];
   const first = 1;
   const second = 2;
   const debounced = SearchQueryRunner.debounce((value) => calls.push(value), 20);

   debounced(first);
   debounced(second);
   await new Promise((resolve) => setTimeout(resolve, 40));

   assert.deepEqual(calls, [second]);
});


test('Test_GetSearchQuery_TestWhitespace_ExpectTrimmed', () => {
   const query = 'lion';
   const inputEl = document.createElement('input');
   inputEl.value = `  ${query}  `;

   const searchQuery = SearchQueryRunner.getSearchQuery(inputEl);

   assert.equal(searchQuery, query);
});


test('Test_ShouldClearForEmptyQuery_TestEmptyDisallowed_ExpectTrue', () => {
   const shouldClear = SearchQueryRunner.shouldClearForEmptyQuery('', false);

   assert.equal(shouldClear, true);
});


test('Test_ShouldClearForEmptyQuery_TestEmptyAllowed_ExpectFalse', () => {
   const shouldClear = SearchQueryRunner.shouldClearForEmptyQuery('', true);

   assert.equal(shouldClear, false);
});


test('Test_ShouldClearForEmptyQuery_TestValue_ExpectFalse', () => {
   const shouldClear = SearchQueryRunner.shouldClearForEmptyQuery('x', false);

   assert.equal(shouldClear, false);
});


test('Test_ClearSearchResults_TestChildren_ExpectEmpty', () => {
   const resultsEl = document.createElement('div');
   resultsEl.appendChild(document.createElement('div'));

   SearchQueryRunner.clearSearchResults(resultsEl);

   assert.equal(resultsEl.children.length, Position.FIRST);
});


test('Test_CreateRequestTracker_TestIds_ExpectCurrent', () => {
   const tracker = SearchQueryRunner.createRequestTracker();
   const first = tracker.nextRequestId();
   const second = tracker.nextRequestId();

   assert.equal(tracker.isCurrentRequest(first), false);
   assert.equal(tracker.isCurrentRequest(second), true);
});


test('Test_LogSearchError_TestError_ExpectWarn', () => {
   const warns = [];
   const originalWarn = console.warn;
   console.warn = (...args) => warns.push(args);

   using cleanup = deferCleanup(() => {
      console.warn = originalWarn;
   });

   SearchQueryRunner.logSearchError('boom');

   assert.match(String(warns.at(Position.FIRST).at(Position.FIRST)), /failed to fetch results/);
});


test('Test_BuildSearchRequest_TestFlagsAndContext_ExpectMerged', async () => {
   const query = 'lion';
   const includeAnimals = true;
   const date = VisitDateValidator.isoDateString(2026, 1, 1);

   const request = await SearchQueryRunner.buildSearchRequest({
      query,
      getIncludeFlags: () => ({ includeAnimals }),
      getContext: async () => ({ date }),
   });

   assert.deepEqual(request, {
      query,
      includeAnimals,
      date,
   });
});


test('Test_CreateSearchRunner_TestSuccess_ExpectRendered', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalFlatten = SearchBuilder.flattenSearchRows;
   const originalRender = SearchResultsRenderer.renderSearchResults;
   const renders = [];
   const lion = { species: AFRICAN_LION };

   SearchClient.searchZoo = async () => ({ animals: [lion] });
   SearchBuilder.flattenSearchRows = (response) => response.animals;
   SearchResultsRenderer.renderSearchResults = (_resultsEl, rows) => {
      renders.push(rows);
   };

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      SearchBuilder.flattenSearchRows = originalFlatten;
      SearchResultsRenderer.renderSearchResults = originalRender;
   });

   const inputEl = document.createElement('input');
   inputEl.value = 'lion';
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl: document.createElement('div'),
      getIncludeFlags: () => ({ includeAnimals: true }),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: () => {},
   });
   await runSearch();

   assert.deepEqual(renders, [[lion]]);
});


test('Test_CreateSearchRunner_TestEmptyQuery_ExpectCleared', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalFlatten = SearchBuilder.flattenSearchRows;
   const originalRender = SearchResultsRenderer.renderSearchResults;
   SearchClient.searchZoo = async () => ({ animals: [] });
   SearchBuilder.flattenSearchRows = (response) => response.animals;
   SearchResultsRenderer.renderSearchResults = () => {};

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      SearchBuilder.flattenSearchRows = originalFlatten;
      SearchResultsRenderer.renderSearchResults = originalRender;
   });

   const inputEl = document.createElement('input');
   const resultsEl = document.createElement('div');
   resultsEl.appendChild(document.createElement('div'));
   inputEl.value = '';
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl,
      getIncludeFlags: () => ({}),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: () => {},
   });
   await runSearch();

   assert.equal(resultsEl.children.length, Position.FIRST);
});


test('Test_CreateSearchRunner_TestStaleThenFresh_ExpectFreshOnly', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalFlatten = SearchBuilder.flattenSearchRows;
   const originalRender = SearchResultsRenderer.renderSearchResults;
   const renders = [];
   const fresh = { species: 'Fresh' };
   let resolveFirst;

   SearchBuilder.flattenSearchRows = (response) => response.animals;
   SearchResultsRenderer.renderSearchResults = (_resultsEl, rows) => {
      renders.push(rows);
   };

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      SearchBuilder.flattenSearchRows = originalFlatten;
      SearchResultsRenderer.renderSearchResults = originalRender;
   });

   const inputEl = document.createElement('input');
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl: document.createElement('div'),
      getIncludeFlags: () => ({}),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: () => {},
   });
   inputEl.value = 'stale';
   SearchClient.searchZoo = () => new Promise((resolve) => {
      resolveFirst = resolve;
   });
   const firstRun = runSearch();
   inputEl.value = 'fresh';
   SearchClient.searchZoo = async () => ({ animals: [fresh] });
   await runSearch();
   resolveFirst({ animals: [{ species: 'Stale' }] });
   await firstRun;

   assert.deepEqual(renders.at(Position.LAST), [fresh]);
   assert.equal(renders.some((rows) => rows.at(Position.FIRST)?.species === 'Stale'), false);
});


test('Test_CreateSearchRunner_TestError_ExpectOnError', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalFlatten = SearchBuilder.flattenSearchRows;
   const originalRender = SearchResultsRenderer.renderSearchResults;
   const errors = [];
   SearchClient.searchZoo = async () => {
      throw new Error('network');
   };
   SearchBuilder.flattenSearchRows = (response) => response.animals;
   SearchResultsRenderer.renderSearchResults = () => {};

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      SearchBuilder.flattenSearchRows = originalFlatten;
      SearchResultsRenderer.renderSearchResults = originalRender;
   });

   const inputEl = document.createElement('input');
   inputEl.value = 'tiger';
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl: document.createElement('div'),
      getIncludeFlags: () => ({}),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: (error) => errors.push(error),
   });
   await runSearch();

   assert.equal(errors.length, Position.SECOND);
});


test('Test_CreateSearchRunner_TestStaleSuccess_ExpectSkipRender', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalFlatten = SearchBuilder.flattenSearchRows;
   const originalRender = SearchResultsRenderer.renderSearchResults;
   const renders = [];
   const lionQuery = 'lion';
   const tigerQuery = 'tiger';
   const tiger = { species: AMUR_TIGER };
   let resolveFirstSearch;
   const lionResult = new Promise((resolve) => {
      resolveFirstSearch = resolve;
   });

   SearchClient.searchZoo = async (request) => {
      if (request.query === lionQuery) {
         return lionResult;
      }

      return { animals: [tiger] };
   };
   SearchBuilder.flattenSearchRows = (response) => response.animals;
   SearchResultsRenderer.renderSearchResults = (_resultsEl, rows) => {
      renders.push(rows);
   };

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      SearchBuilder.flattenSearchRows = originalFlatten;
      SearchResultsRenderer.renderSearchResults = originalRender;
   });

   const inputEl = document.createElement('input');
   inputEl.value = lionQuery;
   const runSearch = SearchQueryRunner.createSearchRunner({
      inputEl,
      resultsEl: document.createElement('div'),
      getIncludeFlags: () => ({}),
      getContext: async () => ({}),
      onFocusRow: () => {},
      allowEmptyQuery: false,
      onError: () => {},
   });
   const firstSearch = runSearch();
   inputEl.value = tigerQuery;
   const secondSearch = runSearch();
   resolveFirstSearch({ animals: [{ species: AFRICAN_LION }] });
   await firstSearch;
   await secondSearch;

   assert.deepEqual(renders, [[tiger]]);
});


test('Test_ClearSearchResults_TestStatus_ExpectStatusCleared', () => {
   const bodyEl = document.createElement('div');
   const resultsEl = document.createElement('div');
   const statusEl = document.createElement('div');
   statusEl.className = 'results-status';

   bodyEl.append(resultsEl, statusEl);
   resultsEl.appendChild(document.createElement('div'));
   ResultsStatus.update(resultsEl, 1);

   SearchQueryRunner.clearSearchResults(resultsEl);

   assert.equal(resultsEl.children.length, Position.FIRST);
   assert.equal(statusEl.textContent, '');
});


test('Test_CreateSearchRunner_TestFailedSearch_ExpectInputKeptAndResultsCleared', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalWarn = console.warn;
   const warnings = [];
   console.warn = (...args) => warnings.push(args);

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      console.warn = originalWarn;
   });

   const { state, inputEl, resultsEl, runSearch } = _createSearchWithFailureControl();
   const bodyEl = document.createElement('div');
   const statusEl = document.createElement('div');
   statusEl.className = 'results-status';
   bodyEl.append(resultsEl, statusEl);

   inputEl.value = TIGER_QUERY;
   await runSearch();
   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
   assert.notEqual(statusEl.textContent, '');

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   assert.equal(inputEl.value, LION_QUERY);
   assert.equal(resultsEl.children.length, Position.FIRST);
   assert.equal(resultsEl.textContent, '');
   assert.equal(statusEl.textContent, '');
   assert.equal(warnings.length, Position.SECOND);

   state.fails = false;
   await runSearch();

   assert.equal(inputEl.value, LION_QUERY);
   assert.ok(resultsEl.textContent.includes(AFRICAN_LION));
   assert.equal(resultsEl.textContent.includes(AMUR_TIGER), false);
});


test('Test_CreateSearchRunner_TestFirstSearchFailure_ExpectInputKeptWithoutResultsMessage', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalWarn = console.warn;
   console.warn = () => {};

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      console.warn = originalWarn;
   });

   const { state, inputEl, resultsEl, runSearch } = _createSearchWithFailureControl();
   const bodyEl = document.createElement('div');
   const statusEl = document.createElement('div');
   statusEl.className = 'results-status';
   bodyEl.append(resultsEl, statusEl);

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   assert.equal(inputEl.value, LION_QUERY);
   assert.equal(bodyEl.textContent, '');
   assert.equal(resultsEl.children.length, Position.FIRST);
});


test('Test_CreateSearchRunner_TestStaleSearchFailure_ExpectNewerResultsKept', async () => {
   const originalSearch = SearchClient.searchZoo;
   const originalWarn = console.warn;
   const warnings = [];
   console.warn = (...args) => warnings.push(args);

   using cleanup = deferCleanup(() => {
      SearchClient.searchZoo = originalSearch;
      console.warn = originalWarn;
   });

   const { state, inputEl, resultsEl, runSearch } = _createSearchWithFailureControl();
   const pending = Promise.withResolvers();
   state.pending = pending.promise;
   inputEl.value = 'li';
   const staleRun = runSearch();
   await Promise.resolve();
   await Promise.resolve();

   state.pending = null;
   inputEl.value = LION_QUERY;
   await runSearch();
   const newerResults = resultsEl.innerHTML;
   assert.ok(resultsEl.textContent.includes(AFRICAN_LION));

   pending.reject(new TypeError(FAILED_TO_FETCH));
   await staleRun;

   assert.equal(inputEl.value, LION_QUERY);
   assert.equal(resultsEl.innerHTML, newerResults);
   assert.equal(warnings.length, Position.FIRST);
});


test('Test_CreateSearchRunner_TestReconnectAfterFailedSearch_ExpectCurrentResultsRendered', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, errors, runSearch, reconnect } = search;

   inputEl.value = LION_QUERY;
   await runSearch();
   assert.ok(resultsEl.textContent.includes(AFRICAN_LION));

   state.fails = true;
   inputEl.value = TIGER_QUERY;
   await runSearch();

   assert.equal(inputEl.value, TIGER_QUERY);
   assert.equal(resultsEl.children.length, Position.FIRST);
   assert.equal(errors.length, Position.SECOND);

   reconnect();
   await setImmediate();

   assert.equal(inputEl.value, TIGER_QUERY);
   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
   assert.equal(resultsEl.textContent.includes(AFRICAN_LION), false);
   assert.deepEqual(state.requests.map((request) => request.query), [LION_QUERY, TIGER_QUERY, TIGER_QUERY]);
});


test('Test_CreateSearchRunner_TestReconnectAfterRepeatedFailuresAndFilterChange_ExpectOnlyCurrentSearch', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, errors, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();
   inputEl.value = TIGER_QUERY;
   await runSearch();

   state.requests.length = 0;
   state.includeAnimals = false;
   reconnect();
   await setImmediate();

   assert.deepEqual(state.requests, [{ query: TIGER_QUERY, includeAnimals: false }]);
   assert.equal(resultsEl.textContent.includes(AFRICAN_LION), false);
   assert.equal(resultsEl.textContent.includes(AMUR_TIGER), false);
   assert.equal(errors.length, Position.THIRD);
});


test('Test_CreateSearchRunner_TestInputChangedBeforeDebounceAndReconnect_ExpectCurrentInputSearched', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   inputEl.value = TIGER_QUERY;
   state.requests.length = 0;
   reconnect();
   await setImmediate();

   assert.deepEqual(state.requests, [{ query: TIGER_QUERY, includeAnimals: true }]);
   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
});


test('Test_CreateSearchRunner_TestInputClearedBeforeReconnect_ExpectNoResults', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   inputEl.value = '';
   await runSearch();
   state.requests.length = 0;
   reconnect();
   await setImmediate();

   assert.deepEqual(state.requests, []);
   assert.equal(resultsEl.children.length, Position.FIRST);
   assert.equal(resultsEl.textContent, '');

   state.fails = true;
   inputEl.value = TIGER_QUERY;
   await runSearch();
   inputEl.value = '';
   state.requests.length = 0;
   reconnect();
   await setImmediate();

   assert.deepEqual(state.requests, []);
   assert.equal(resultsEl.children.length, Position.FIRST);
   assert.equal(resultsEl.textContent, '');
});


test('Test_CreateSearchRunner_TestNewerSearchSucceededBeforeReconnect_ExpectNoDuplicateSearch', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   state.fails = false;
   inputEl.value = TIGER_QUERY;
   await runSearch();
   state.requests.length = 0;

   reconnect();
   await setImmediate();

   assert.deepEqual(state.requests, []);
   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
});


test('Test_CreateSearchRunner_TestStaleReconnectResult_ExpectNewerResultsKept', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = LION_QUERY;
   await runSearch();

   const pending = Promise.withResolvers();
   state.pending = pending.promise;
   reconnect();
   await setImmediate();
   assert.equal(state.requests.length, Position.THIRD);

   state.pending = null;
   inputEl.value = TIGER_QUERY;
   await runSearch();
   pending.resolve(SearchClient.normalizeSearchResponse({
      animals: [{ species: AFRICAN_LION, name: AFRICAN_LION }],
   }));
   await setImmediate();

   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
   assert.equal(resultsEl.textContent.includes(AFRICAN_LION), false);
});


test('Test_CreateSearchRunner_TestReconnectSearchFailsAgain_ExpectRetryOnFollowingReconnect', async () => {
   const search = _createReconnectSearch();
   using cleanup = search.cleanup;
   const { state, inputEl, resultsEl, runSearch, reconnect } = search;

   state.fails = true;
   inputEl.value = TIGER_QUERY;
   await runSearch();

   const pending = Promise.withResolvers();
   state.pending = pending.promise;
   reconnect();
   await setImmediate();
   state.pending = null;
   pending.reject(new TypeError(FAILED_TO_FETCH));
   await setImmediate();

   assert.equal(resultsEl.children.length, Position.FIRST);

   reconnect();
   await setImmediate();

   assert.ok(resultsEl.textContent.includes(AMUR_TIGER));
});
