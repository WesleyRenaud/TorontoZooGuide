import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ScheduleItemResultsBuilder } from '../../../../scripts/itinerary/panel/scheduleItemResultsBuilder.js';
import { ItemButtonName } from '../../../../scripts/shared/itemButtonName.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


test('Test_CreateEmptyState_TestText_ExpectEmptyNode', () => {
   const emptyText = 'No results';

   const empty = ScheduleItemResultsBuilder.createEmptyState(emptyText);

   assert.equal(empty.className, 'itin-empty');
   assert.equal(empty.textContent, emptyText);
});


test('Test_CreateSelectButton_TestUnselected_ExpectAddSymbol', () => {
   const selected = false;

   const { button } = ScheduleItemResultsBuilder.createSelectButton({
      isSelected: () => selected,
      onSelect: () => {},
   });

   assert.equal(button.tagName, 'button');
   assert.equal(button.textContent, Strings.itinerary.actions.addSymbol);
   assert.equal(button.getAttribute('aria-pressed'), String(selected));
});


test('Test_CreateSelectButton_TestUnselected_ExpectSelectAriaWithItemName', () => {
   const name = AFRICAN_LION;

   const { button } = ScheduleItemResultsBuilder.createSelectButton({
      name,
      isSelected: () => false,
      onSelect: () => {},
   });

   assert.equal(
      button.getAttribute('aria-label'),
      ItemButtonName.fromTemplate(Strings.itinerary.scheduleItem.selectItem, name)
   );
});


test('Test_CreateSelectButton_TestSelected_ExpectAddedState', () => {
   let selected = false;
   const name = AFRICAN_LION;
   const { button, updateButtonState } = ScheduleItemResultsBuilder.createSelectButton({
      name,
      isSelected: () => selected,
      onSelect: () => {},
   });
   const nameBeforeToggle = button.getAttribute('aria-label');
   selected = true;

   updateButtonState();

   assert.equal(button.textContent, '✓');
   assert.equal(button.classList.contains('is-added'), selected);
   assert.equal(button.getAttribute('aria-pressed'), String(selected));
   assert.equal(nameBeforeToggle, ItemButtonName.fromTemplate(Strings.itinerary.scheduleItem.selectItem, name));
   assert.equal(button.getAttribute('aria-label'), nameBeforeToggle);
});


test('Test_CreateSelectButton_TestClick_ExpectOnSelect', () => {
   const selected = false;
   const selects = [];
   const { button } = ScheduleItemResultsBuilder.createSelectButton({
      isSelected: () => selected,
      onSelect: () => { selects.push(true); },
   });

   button.listeners.click({ stopPropagation() {} });

   assert.deepEqual(selects, [true]);
});


test('Test_CreateResultRow_TestSelected_ExpectPressed', () => {
   const rowId = 'lion';
   const row = { id: rowId };
   const left = document.createElement('div');
   left.className = 'left';

   const item = ScheduleItemResultsBuilder.createResultRow({
      row,
      getId: (nextRow) => nextRow.id,
      getTitle: (nextRow) => nextRow.name,
      selectedRowId: rowId,
      renderRowLeft: () => left,
      onSelectRow: () => {},
   });

   const button = item.querySelector('.schedule-item-select-btn');

   assert.equal(item.classList.contains('is-selected'), true);
   assert.equal(item.getAttribute('role'), null);
   assert.equal(button.getAttribute('aria-pressed'), String(true));
});


test('Test_CreateResultRow_TestClick_ExpectSelectedId', () => {
   const rowId = 'lion';
   const row = { id: rowId };
   const selectedIds = [];
   const left = document.createElement('div');
   left.className = 'left';
   const item = ScheduleItemResultsBuilder.createResultRow({
      row,
      getId: (nextRow) => nextRow.id,
      getTitle: (nextRow) => nextRow.name,
      selectedRowId: rowId,
      renderRowLeft: () => left,
      onSelectRow: (_row, id) => { selectedIds.push(id); },
   });

   item.listeners.click();

   assert.deepEqual(selectedIds, [rowId]);
});


test('Test_CreateResultRow_TestRow_ExpectSelectAriaFromTitleGetter', () => {
   const row = { id: 'lion', name: AFRICAN_LION };

   const item = ScheduleItemResultsBuilder.createResultRow({
      row,
      getId: (nextRow) => nextRow.id,
      getTitle: (nextRow) => nextRow.name,
      selectedRowId: '',
      renderRowLeft: () => document.createElement('div'),
      onSelectRow: () => {},
   });
   const button = item.querySelector('.schedule-item-select-btn');

   assert.equal(button.tagName, 'button');
   assert.equal(
      button.getAttribute('aria-label'),
      ItemButtonName.fromTemplate(Strings.itinerary.scheduleItem.selectItem, row.name)
   );
});
