import assert from 'node:assert/strict';
import test from 'node:test';

import { ExploreFilter } from '../../../scripts/search/exploreFilter.js';
import { ExploreFilterBinder } from '../../../scripts/search/exploreFilterBinder.js';
import { Strings } from '../../../scripts/strings.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createCheckbox(value, { checked = false, label = value } = {}) {
   const checkbox = document.createElement('input');
   checkbox.type = 'checkbox';
   checkbox.value = value;
   checkbox.checked = checked;

   const labelEl = document.createElement('label');
   const labelText = document.createElement('span');
   labelText.textContent = label;
   labelEl.append(labelText, checkbox);
   checkbox.closest = (selector) => (selector === 'label' ? labelEl : null);

   return checkbox;
}


function _createDropdownFixture({
   id = 'typeFilter',
   dropdownId = 'typeFilterDropdown',
} = {}) {
   const multiSelect = document.createElement('div');
   const button = document.createElement('button');
   const dropdown = document.createElement('div');
   const focusCalls = [];

   if (id) {
      multiSelect.id = id;
   }

   if (dropdownId) {
      dropdown.id = dropdownId;
   }

   button.className = 'multi-select-button';
   dropdown.className = 'multi-select-dropdown';
   button.focus = () => {
      focusCalls.push(true);
      document.activeElement = button;
   };
   multiSelect.append(button, dropdown);

   return {
      multiSelect,
      button,
      dropdown,
      focusCalls,
   };
}


function _captureDocumentListeners() {
   const documentListeners = {};
   const originalAdd = document.addEventListener;
   document.addEventListener = (eventName, handler) => {
      documentListeners[eventName] = handler;
   };

   return {
      documentListeners,
      restore() {
         document.addEventListener = originalAdd;
      },
   };
}


function _escapeEvent(overrides = {}) {
   const event = {
      key: 'Escape',
      defaultPrevented: false,
      preventDefault() {
         event.defaultPrevented = true;
      },
      stopPropagation() {
         event.stopped = true;
      },
      ...overrides,
   };

   return event;
}


test('Test_GetSelectedTransportationRoute_TestMissing_ExpectNone', () => {
   const route = ExploreFilterBinder.getSelectedTransportationRoute();

   assert.equal(route, 'none');
});


test('Test_GetSelectedTransportationRoute_TestChecked_ExpectValue', () => {
   const value = 'summer';
   const input = document.createElement('input');
   input.name = 'transportationRoute-zoomobile';
   input.value = value;
   input.checked = true;
   document.body.appendChild(input);
   const originalQuery = document.querySelector;
   document.querySelector = (selector) => (
      selector === ExploreFilterBinder.TRANSPORTATION_ROUTE_SELECTOR ? input : originalQuery(selector)
   );

   using cleanup = deferCleanup(() => {
      document.querySelector = originalQuery;
   });

   const route = ExploreFilterBinder.getSelectedTransportationRoute();

   assert.equal(route, value);
});


test('Test_HasTransportationRoute_TestNone_ExpectFalse', () => {
   const hasRoute = ExploreFilterBinder.hasTransportationRoute('none');

   assert.equal(hasRoute, false);
});


test('Test_HasTransportationRoute_TestSummer_ExpectTrue', () => {
   const hasRoute = ExploreFilterBinder.hasTransportationRoute('summer');

   assert.equal(hasRoute, true);
});


test('Test_CreateFallbackExploreFilter_TestDefault_ExpectAnimalFlags', () => {
   const original = ExploreFilter.buildExploreSearchIncludeFlags;
   ExploreFilter.buildExploreSearchIncludeFlags = (types, route) => ({ types, route });

   using cleanup = deferCleanup(() => {
      ExploreFilter.buildExploreSearchIncludeFlags = original;
   });

   const filter = ExploreFilterBinder.createFallbackExploreFilter();

   assert.deepEqual(filter.getSelectedTypes(), [ItemType.ANIMAL]);
   assert.deepEqual(filter.buildSearchIncludeFlags(), {
      types: [ItemType.ANIMAL],
      route: 'none',
   });
});


test('Test_GetFilterRefs_TestMultiSelect_ExpectRefs', () => {
   const multiSelect = document.createElement('div');
   const button = document.createElement('button');
   button.className = 'multi-select-button';
   const dropdown = document.createElement('div');
   dropdown.className = 'multi-select-dropdown';
   const checkbox = _createCheckbox(ItemType.ANIMAL);
   dropdown.appendChild(checkbox.closest('label'));
   dropdown.querySelectorAll = (selector) => (
      selector === 'input[type="checkbox"]' ? [checkbox] : []
   );
   const chipContainer = document.createElement('div');
   chipContainer.className = 'selected-values';
   multiSelect.append(button, dropdown, chipContainer);

   const refs = ExploreFilterBinder.getFilterRefs(multiSelect);

   assert.equal(refs.button, button);
   assert.equal(refs.dropdown, dropdown);
   assert.equal(refs.chipContainer, chipContainer);
   assert.equal(refs.checkboxes.length, Position.SECOND);
});


test('Test_GetCheckboxLabel_TestLabel_ExpectText', () => {
   const label = 'Animals';
   const labeled = _createCheckbox(ItemType.ANIMAL, { label });

   const text = ExploreFilterBinder.getCheckboxLabel(labeled);

   assert.equal(text, label);
});


test('Test_CreateNoSelectionChip_TestDefault_ExpectNone', () => {
   const noneChip = ExploreFilterBinder.createNoSelectionChip();

   assert.equal(noneChip.className, 'filter-none');
   assert.equal(noneChip.textContent, Strings.map.transportationRoute.none);
});


test('Test_CreateFilterChip_TestLabel_ExpectChip', () => {
   const label = 'Animals';

   const chip = ExploreFilterBinder.createFilterChip(label);

   assert.equal(chip.className, 'filter-chip');
   assert.equal(chip.textContent, label);
});


test('Test_GetSelectedTypeValues_TestNoneRoute_ExpectCheckedOnly', () => {
   const animal = _createCheckbox(ItemType.ANIMAL, { checked: true });
   const restaurant = _createCheckbox(ItemType.RESTAURANT, { checked: false });

   const values = ExploreFilterBinder.getSelectedTypeValues([animal, restaurant], 'none');

   assert.deepEqual(values, [ItemType.ANIMAL]);
});


test('Test_GetSelectedTypeValues_TestSummerRoute_ExpectIncludesTransportation', () => {
   const animal = _createCheckbox(ItemType.ANIMAL, { checked: true });
   const restaurant = _createCheckbox(ItemType.RESTAURANT, { checked: false });
   const route = 'summer';

   const values = ExploreFilterBinder.getSelectedTypeValues([animal, restaurant], route);

   assert.deepEqual(values, [ItemType.ANIMAL, ItemType.TRANSPORTATION_ROUTE]);
});


test('Test_RenderSelectedChips_TestEmpty_ExpectNoneChip', () => {
   const chipContainer = document.createElement('div');
   const animal = _createCheckbox(ItemType.ANIMAL, { checked: false, label: 'Animals' });

   ExploreFilterBinder.renderSelectedChips(chipContainer, [animal]);

   assert.equal(chipContainer.children.at(Position.FIRST).className, 'filter-none');
});


test('Test_RenderSelectedChips_TestSelected_ExpectChip', () => {
   const chipContainer = document.createElement('div');
   const label = 'Animals';
   const animal = _createCheckbox(ItemType.ANIMAL, { checked: true, label });

   ExploreFilterBinder.renderSelectedChips(chipContainer, [animal]);

   assert.equal(chipContainer.children.at(Position.FIRST).className, 'filter-chip');
   assert.equal(chipContainer.children.at(Position.FIRST).textContent, label);
});


test('Test_RenderSelectedChips_TestMissingContainer_ExpectNoOp', () => {
   const animal = _createCheckbox(ItemType.ANIMAL, { checked: true, label: 'Animals' });

   const render = () => ExploreFilterBinder.renderSelectedChips(null, [animal]);

   assert.doesNotThrow(render);
});


test('Test_CreateExploreFilterState_TestSelection_ExpectFlags', () => {
   const original = ExploreFilter.buildExploreSearchIncludeFlags;
   const route = 'summer';
   ExploreFilter.buildExploreSearchIncludeFlags = (types, nextRoute) => ({ types, route: nextRoute });

   using cleanup = deferCleanup(() => {
      ExploreFilter.buildExploreSearchIncludeFlags = original;
   });

   const animal = _createCheckbox(ItemType.ANIMAL, { checked: true });
   const state = ExploreFilterBinder.createExploreFilterState({
      checkboxes: [animal],
      getTransportationRoute: () => route,
   });

   assert.deepEqual(state.getSelectedTypes(), [ItemType.ANIMAL, ItemType.TRANSPORTATION_ROUTE]);
   assert.deepEqual(state.buildSearchIncludeFlags(), {
      types: [ItemType.ANIMAL, ItemType.TRANSPORTATION_ROUTE],
      route,
   });
});


test('Test_IsDropdownOpen_TestClosed_ExpectFalse', () => {
   const multiSelect = document.createElement('div');

   assert.equal(ExploreFilterBinder.isDropdownOpen(multiSelect), false);
});


test('Test_BindDropdownEvents_TestMissingRefs_ExpectNoop', () => {
   const bind = () => {
      ExploreFilterBinder.bindDropdownEvents();
      ExploreFilterBinder.bindDropdownEvents({
         multiSelect: null,
         button: document.createElement('button'),
         dropdown: document.createElement('div'),
      });
      ExploreFilterBinder.bindDropdownEvents({
         multiSelect: document.createElement('div'),
         button: null,
         dropdown: document.createElement('div'),
      });
      ExploreFilterBinder.bindDropdownEvents({
         multiSelect: document.createElement('div'),
         button: document.createElement('button'),
         dropdown: null,
      });
   };

   assert.doesNotThrow(bind);
});


test('Test_BindDropdownEvents_TestOpenClose_ExpectToggleAndExpanded', () => {
   const { multiSelect, button, dropdown, focusCalls } = _createDropdownFixture();
   const { documentListeners, restore } = _captureDocumentListeners();

   using cleanup = deferCleanup(restore);

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });
   const initialExpanded = button.getAttribute('aria-expanded');
   const controls = button.getAttribute('aria-controls');
   button.listeners.click({ stopPropagation() {} });
   const opened = multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS);
   const openedExpanded = button.getAttribute('aria-expanded');
   dropdown.listeners.click({ stopPropagation() {} });
   documentListeners.click();
   const closed = multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS);
   const closedExpanded = button.getAttribute('aria-expanded');

   assert.equal(initialExpanded, 'false');
   assert.equal(controls, dropdown.id);
   assert.equal(opened, true);
   assert.equal(openedExpanded, 'true');
   assert.equal(closed, false);
   assert.equal(closedExpanded, 'false');
   assert.deepEqual(focusCalls, []);
});


test('Test_BindDropdownEvents_TestMissingPanelId_ExpectNoControls', () => {
   const { multiSelect, button, dropdown } = _createDropdownFixture({
      dropdownId: null,
   });

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });

   assert.equal(button.getAttribute('aria-controls'), null);
});


test('Test_BindDropdownEvents_TestExistingPanelId_ExpectReusedControls', () => {
   const existingId = 'existingFilterPanel';
   const { multiSelect, button, dropdown } = _createDropdownFixture({
      dropdownId: existingId,
   });

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });

   assert.equal(dropdown.id, existingId);
   assert.equal(button.getAttribute('aria-controls'), existingId);
});


test('Test_BindDropdownEvents_TestEscapeWhenOpen_ExpectCloseAndRestoreFocus', () => {
   const { multiSelect, button, dropdown, focusCalls } = _createDropdownFixture();
   const { documentListeners, restore } = _captureDocumentListeners();

   using cleanup = deferCleanup(restore);

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });
   button.listeners.click({ stopPropagation() {} });
   document.activeElement = button;
   const event = _escapeEvent();
   documentListeners.keydown(event);

   assert.equal(multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS), false);
   assert.equal(button.getAttribute('aria-expanded'), 'false');
   assert.equal(event.defaultPrevented, true);
   assert.equal(event.stopped, true);
   assert.deepEqual(focusCalls, [true]);
});


test('Test_BindDropdownEvents_TestEscapeWhenClosed_ExpectNoOp', () => {
   const { multiSelect, button, dropdown, focusCalls } = _createDropdownFixture();
   const { documentListeners, restore } = _captureDocumentListeners();

   using cleanup = deferCleanup(restore);

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });
   document.activeElement = button;
   const event = _escapeEvent();
   documentListeners.keydown(event);

   assert.equal(multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS), false);
   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(focusCalls, []);
});


test('Test_BindDropdownEvents_TestEscapeWhenFocusElsewhere_ExpectStaysOpen', () => {
   const { multiSelect, button, dropdown, focusCalls } = _createDropdownFixture();
   const { documentListeners, restore } = _captureDocumentListeners();
   const outside = document.createElement('input');

   using cleanup = deferCleanup(restore);

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });
   button.listeners.click({ stopPropagation() {} });
   document.activeElement = outside;
   const event = _escapeEvent();
   documentListeners.keydown(event);

   assert.equal(multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS), true);
   assert.equal(button.getAttribute('aria-expanded'), 'true');
   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(focusCalls, []);
});


test('Test_BindDropdownEvents_TestButtonToggleClose_ExpectExpandedFalse', () => {
   const { multiSelect, button, dropdown } = _createDropdownFixture();
   const { restore } = _captureDocumentListeners();

   using cleanup = deferCleanup(restore);

   ExploreFilterBinder.bindDropdownEvents({ multiSelect, button, dropdown });
   button.listeners.click({ stopPropagation() {} });
   button.listeners.click({ stopPropagation() {} });

   assert.equal(multiSelect.classList.contains(ExploreFilterBinder.OPEN_CLASS), false);
   assert.equal(button.getAttribute('aria-expanded'), 'false');
});


test('Test_BindCheckboxEvents_TestChange_ExpectCallbacks', () => {
   const checkbox = _createCheckbox(ItemType.ANIMAL, { checked: true });
   const changes = [];
   const unchecked = [];
   const selectionChanged = [];

   ExploreFilterBinder.bindCheckboxEvents({
      checkboxes: [checkbox],
      getSelectedTypes: () => [],
      onAnimalsUnchecked: () => unchecked.push(true),
      onChange: () => changes.push(true),
      onSelectionChanged: () => selectionChanged.push(true),
   });
   checkbox.listeners.change();

   assert.deepEqual(selectionChanged, [true]);
   assert.deepEqual(unchecked, [true]);
   assert.deepEqual(changes, [true]);
});
