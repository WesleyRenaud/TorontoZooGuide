import assert from 'node:assert/strict';
import { afterEach, test } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ScheduleItemResults } from '../../../../scripts/itinerary/panel/scheduleItemResults.js';
import { ScheduleItemKeySeparator } from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { ResultsStatus } from '../../../../scripts/shared/resultsStatus.js';
import { Strings } from '../../../../scripts/strings.js';
import {
   createDomNode,
   installDocument,
   teardownDocument,
} from '../../helpers/domMock.mjs';

const AMUR_TIGER = TestPlaces.animals.AMUR_TIGER;
const CONSERVATION_CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL;
const EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS;
const NO_MATCHING_ITEMS = 'No matching items';

function _findSelectButton(row) {
   return row.children.find((child) => (
      child.className?.includes('schedule-item-select-btn')
   ));
}

function _createSingleSelectHandler() {
   let selectedRowId = '';

   return {
      getSelectedRowId: () => selectedRowId,
      onSelectRow(_row, id) {
         selectedRowId = selectedRowId === id ? '' : id;
      },
   };
}

function _renderRows(resultsEl, rows, selection) {
   ScheduleItemResults.renderScheduleItemSearchResults({
      resultsEl,
      rows,
      emptyText: NO_MATCHING_ITEMS,
      getId: (row) => (
         row.species
            ? [row.species, row.exhibit].join(ScheduleItemKeySeparator.VALUE)
            : row.name
      ),
      getTitle: (row) => row.name,
      selectedRowId: selection.getSelectedRowId(),
      renderRowLeft: () => createDomNode('div', 'row-left'),
      onSelectRow: (row, id) => {
         selection.onSelectRow(row, id);
         _renderRows(resultsEl, rows, selection);
      },
   });
}

afterEach(() => {
   teardownDocument();
});


function _makeResultsWithStatus() {
   const bodyEl = createDomNode('div', 'schedule-item-module-body');
   const resultsEl = createDomNode('div', 'schedule-item-results');
   const statusEl = createDomNode('div', 'results-status');

   bodyEl.append(resultsEl, statusEl);

   return { resultsEl, statusEl };
}


function _renderResultRows(resultsEl, rows) {
   ScheduleItemResults.renderScheduleItemSearchResults({
      resultsEl,
      rows,
      emptyText: NO_MATCHING_ITEMS,
      getId: (row) => row.name,
      getTitle: (row) => row.name,
      renderRowLeft: () => createDomNode('div', 'row-left'),
      onSelectRow: () => {},
   });
}


test('Test_RenderScheduleItemSearchResults_TestNoRows_ExpectEmptyState', () => {
   installDocument();
   const emptyText = NO_MATCHING_ITEMS;
   const resultsEl = createDomNode('div', 'schedule-item-results');

   ScheduleItemResults.renderScheduleItemSearchResults({
      resultsEl,
      rows: [],
      emptyText,
      getId: () => 'id',
      renderRowLeft: () => createDomNode('div'),
      onSelectRow: () => {},
   });

   assert.equal(resultsEl.children.at(Position.FIRST).textContent, emptyText);
});


test('Test_RenderScheduleItemSearchResults_TestMissingResultsEl_ExpectNoOp', () => {
   assert.doesNotThrow(() => {
      ScheduleItemResults.renderScheduleItemSearchResults({
         resultsEl: null,
         rows: [{ name: CONSERVATION_CAROUSEL }],
      });
   });
});


test('Test_RenderScheduleItemSearchResults_TestSelectedRow_ExpectMarked', () => {
   installDocument();
   const species = AMUR_TIGER;
   const exhibit = EURASIA_WILDS;
   const resultsEl = createDomNode('div', 'schedule-item-results');
   const rows = [{ species, exhibit }];
   const selection = _createSingleSelectHandler();

   _renderRows(resultsEl, rows, selection);
   resultsEl.children.at(Position.FIRST).listeners.click();

   const activeRow = resultsEl.children.at(Position.FIRST);

   assert.equal(
      selection.getSelectedRowId(),
      [species, exhibit].join(ScheduleItemKeySeparator.VALUE)
   );
   assert.equal(_findSelectButton(activeRow).getAttribute('aria-pressed'), String(true));
   assert.match(_findSelectButton(activeRow).className, /is-added/);
});


test('Test_RenderScheduleItemSearchResults_TestReselectSame_ExpectCleared', () => {
   installDocument();
   const species = AMUR_TIGER;
   const exhibit = EURASIA_WILDS;
   const resultsEl = createDomNode('div', 'schedule-item-results');
   const rows = [{ species, exhibit }];
   const selection = _createSingleSelectHandler();

   _renderRows(resultsEl, rows, selection);
   resultsEl.children.at(Position.FIRST).listeners.click();
   resultsEl.children.at(Position.FIRST).listeners.click();

   assert.equal(selection.getSelectedRowId(), '');
   assert.equal(
      _findSelectButton(resultsEl.children.at(Position.FIRST)).getAttribute('aria-pressed'),
      String(false)
   );
});


test('Test_RenderScheduleItemSearchResults_TestKeyboard_ExpectSelected', () => {
   installDocument();
   const name = CONSERVATION_CAROUSEL;
   const resultsEl = createDomNode('div', 'schedule-item-results');
   const selection = _createSingleSelectHandler();

   ScheduleItemResults.renderScheduleItemSearchResults({
      resultsEl,
      rows: [{ name }],
      emptyText: NO_MATCHING_ITEMS,
      getId: () => name,
      getTitle: () => name,
      selectedRowId: selection.getSelectedRowId(),
      renderRowLeft: () => createDomNode('div'),
      onSelectRow: selection.onSelectRow,
   });
   _findSelectButton(resultsEl.children.at(Position.FIRST)).listeners.click({
      stopPropagation() {},
   });

   assert.equal(selection.getSelectedRowId(), name);
});


test('Test_RenderScheduleItemSearchResults_TestRows_ExpectStatusCount', () => {
   installDocument();
   const { resultsEl, statusEl } = _makeResultsWithStatus();
   const rows = [
      { name: CONSERVATION_CAROUSEL },
      { name: 'Greenhouse' },
   ];

   _renderResultRows(resultsEl, rows);

   assert.equal(statusEl.textContent, ResultsStatus.buildText(rows.length));

   _renderResultRows(resultsEl, rows.slice(0, 1));

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.oneResultStatus);

   _renderResultRows(resultsEl, []);

   assert.equal(statusEl.textContent, Strings.itinerary.selectors.noResultsStatus);
});
