import assert from 'node:assert/strict';
import { test } from 'node:test';

import { SelectorControllerFactory } from '../../../../scripts/itinerary/selectors/selectorControllerFactory.js';
import { ItemButtonName } from '../../../../scripts/shared/itemButtonName.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { createDomNode } from '../../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { createLocalStorageMock } from '../../helpers/localStorageMock.mjs';

async function _renderToggleAria(selectorOptions) {
   const elements = _buildStubElements();
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl: createDomNode('div', 'wizard-mount'),
      storageKey: 'tzg.test-selector-item-name',
      getId: (row) => row.id,
      extractRows: () => [],
      ...selectorOptions,
      deps: {
         buildElements: () => elements,
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               options.onRows([{ id: 'lion', name: 'Lion', title: 'African Lion' }]);
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });

   controller.show();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   return elements.resultsEl.querySelector('.itin-add-btn').getAttribute('aria-label');
}

function _buildStubElements() {
   return {
      rootEl: createDomNode('div', 'itin-overlay'),
      bodyEl: createDomNode('div', 'itin-card-body'),
      inputEl: createDomNode('input', 'itin-search-input'),
      resultsEl: createDomNode('div', 'animal-results'),
      prevButtonEl: createDomNode('button', 'itin-prev'),
      nextButtonEl: createDomNode('button', 'itin-next'),
      finishButtonEl: createDomNode('button', 'itin-finish'),
      closeButtonEl: createDomNode('button', 'itin-close'),
   };
}

installDomTestHooks({
   before: () => {
      globalThis.localStorage = createLocalStorageMock();
   },
   after: () => {
      delete globalThis.localStorage;
   },
});


test('Test_Show_TestMountAndHide_ExpectManaged', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const searchedQueries = [];
   const emptyQuery = '';
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector',
      getId: (row) => row.id,
      extractRows: (response) => response.rows,
      topTitle: 'Top',
      h1: 'Heading',
      subtitle: 'Subtitle',
      deps: {
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               searchedQueries.push(options.getQuery());
               options.onRows([{ id: 'lion', name: 'Lion' }]);
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });

   controller.show();

   assert.equal(mountEl.children.length, 1);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   assert.deepEqual(searchedQueries, [emptyQuery]);

   controller.hide();

   assert.equal(mountEl.children.length, 0);
});


test('Test_ShouldSkipClosingSelectionSync_TestUnchangedAfterShow_ExpectTrue', () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-skip',
      getId: (row) => row.id,
      extractRows: () => [],
      deps: {
         buildElements: _buildStubElements,
         createSearchRunner: () => ({
            runCurrentQuery: async () => {},
            scheduleCurrentQuery: () => {},
         }),
      },
   });
   controller.show();

   const shouldSkip = controller.shouldSkipClosingSelectionSync();

   assert.equal(shouldSkip, true);
});


test('Test_NextAndClose_TestHandlers_ExpectCurrentSelection', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const nextSnapshots = [];
   const closeCalls = [];
   const closed = 'closed';
   let builtElements = null;
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-handlers',
      getId: (row) => row.id,
      extractRows: () => [],
      onNext: (snapshot) => {
         nextSnapshots.push(snapshot);
      },
      onClose: () => {
         closeCalls.push(closed);
      },
      deps: {
         buildElements: (...args) => {
            builtElements = _buildStubElements(...args);
            return builtElements;
         },
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               options.onRows([{ id: 'lion', name: 'Lion' }]);
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });
   controller.show();

   builtElements?.nextButtonEl.click();
   builtElements?.closeButtonEl.click();

   assert.deepEqual(nextSnapshots, [[]]);
   assert.deepEqual(closeCalls, [closed]);
});


test('Test_PrevAndFinish_TestHandlers_ExpectCurrentSelection', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const prevSnapshots = [];
   const finishSnapshots = [];
   let builtElements = null;
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-prev-finish',
      getId: (row) => row.id,
      extractRows: () => [],
      onPrev: (snapshot) => {
         prevSnapshots.push(snapshot);
      },
      onFinish: (snapshot) => {
         finishSnapshots.push(snapshot);
      },
      deps: {
         buildElements: (...args) => {
            builtElements = _buildStubElements(...args);
            return builtElements;
         },
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               options.onRows([{ id: 'tiger', name: 'Tiger' }]);
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });
   controller.show();

   builtElements?.prevButtonEl.click();
   builtElements?.finishButtonEl.click();

   assert.deepEqual(prevSnapshots, [[]]);
   assert.deepEqual(finishSnapshots, [[]]);
});


test('Test_RenderExtraControls_TestRerunSearch_ExpectCurrentQuery', async () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const searchedQueries = [];
   const emptyQuery = '';
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-extra',
      getId: (row) => row.id,
      extractRows: () => [],
      topTitle: 'Top',
      h1: 'Heading',
      subtitle: 'Subtitle',
      renderExtraControls: ({ rerunSearch }) => {
         rerunSearch();
      },
      deps: {
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               searchedQueries.push(options.getQuery());
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });

   controller.show();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.deepEqual(searchedQueries, [emptyQuery, emptyQuery]);
});


test('Test_Show_TestSubsequentOpens_ExpectReusedShell', () => {
   const mountEl = createDomNode('div', 'wizard-mount');
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-reuse',
      getId: (row) => row.id,
      extractRows: () => [],
      topTitle: 'Top',
      h1: 'Heading',
      subtitle: 'Subtitle',
      deps: {
         createSearchRunner: () => ({
            runCurrentQuery: async () => {},
            scheduleCurrentQuery: () => {},
         }),
      },
   });
   controller.show();
   const firstRoot = mountEl.children.at(Position.FIRST);

   controller.hide();
   controller.show();

   assert.equal(mountEl.children.at(Position.FIRST), firstRoot);
});


test('Test_Show_TestMissingMount_ExpectNoSearch', async () => {
   const onRowsCalls = [];
   const controllerWithoutMount = SelectorControllerFactory.createItinerarySelectorController({
      storageKey: 'tzg.test-selector-no-mount',
      getId: (row) => row.id,
      extractRows: () => [],
      deps: {
         createSearchRunner: () => ({
            runCurrentQuery: async () => {
               onRowsCalls.push('no-mount');
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });

   controllerWithoutMount.show();
   controllerWithoutMount.hide();

   assert.deepEqual(onRowsCalls, []);
});


test('Test_Show_TestMissingResults_ExpectNoMount', async () => {
   const onRowsCalls = [];
   const mountEl = createDomNode('div', 'wizard-mount');
   const withMount = 'with-mount';
   const controller = SelectorControllerFactory.createItinerarySelectorController({
      mountEl,
      storageKey: 'tzg.test-selector-no-results',
      getId: (row) => row.id,
      extractRows: () => [],
      deps: {
         buildElements: () => ({
            ..._buildStubElements(),
            resultsEl: null,
            inputEl: null,
            rootEl: null,
         }),
         createSearchRunner: (options) => ({
            runCurrentQuery: async () => {
               options.onRows([{ id: 'lion' }]);
               onRowsCalls.push(withMount);
            },
            scheduleCurrentQuery: () => {},
         }),
      },
   });

   controller.show();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.ok(onRowsCalls.includes(withMount));
   assert.equal(mountEl.children.length, 0);
});


test('Test_Show_TestTitleOnly_ExpectToggleAriaUsesTitle', async () => {
   const ariaLabel = await _renderToggleAria({ getTitle: (row) => row.title });

   assert.equal(
      ariaLabel,
      ItemButtonName.fromLabel(
         Strings.itinerary.actions.addSymbol,
         ItemButtonName.fromTemplate(Strings.itinerary.aria.addToItinerary, 'African Lion')
      )
   );
});


test('Test_Show_TestItemNameGetter_ExpectToggleAriaUsesItemName', async () => {
   const ariaLabel = await _renderToggleAria({
      getTitle: (row) => row.title,
      getItemName: (row) => row.name,
   });

   assert.equal(
      ariaLabel,
      ItemButtonName.fromLabel(
         Strings.itinerary.actions.addSymbol,
         ItemButtonName.fromTemplate(Strings.itinerary.aria.addToItinerary, 'Lion')
      )
   );
});
