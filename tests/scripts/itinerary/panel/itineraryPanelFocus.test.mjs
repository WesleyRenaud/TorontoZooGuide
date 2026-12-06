import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ItineraryPanelFocus } from '../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks({
   after: () => {
      ItineraryPanelFocus.clear();
   },
});


function _trackFocus(element) {
   const calls = [];

   element.focus = () => {
      calls.push(element);
   };

   return calls;
}


function _makePanel() {
   const panel = document.querySelector('.itinerary-panel');
   const heading = document.createElement('h2');
   const visibleView = document.createElement('div');
   const hiddenView = document.createElement('div');

   heading.className = 'side-panel-title';
   visibleView.className = 'itin-panel-view';
   hiddenView.className = 'itin-panel-view';
   hiddenView.hidden = true;
   panel.appendChild(heading);
   panel.appendChild(visibleView);
   panel.appendChild(hiddenView);

   return { panel, heading, visibleView, hiddenView };
}


function _keyedButton(key) {
   const button = document.createElement('button');

   ItineraryPanelFocus.assignFocusKey(button, key);
   return button;
}


test('Test_AssignFocusKey_TestBlankOrMissing_ExpectNoAttribute', () => {
   const button = document.createElement('button');

   ItineraryPanelFocus.assignFocusKey(button, '');
   ItineraryPanelFocus.assignFocusKey(null, ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);

   assert.equal(button.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR), null);
});


test('Test_AssignFocusKey_TestKey_ExpectAttribute', () => {
   const button = document.createElement('button');
   const key = ItineraryPanelFocus.KEY_REBUILD_SCHEDULE;

   ItineraryPanelFocus.assignFocusKey(button, key);

   assert.equal(button.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR), key);
});


test('Test_Request_TestBlankKey_ExpectUnchanged', () => {
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
   ItineraryPanelFocus.request('');
   ItineraryPanelFocus.request(null);

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
});


test('Test_RestoreAfterPanelRefresh_TestNoRequest_ExpectNoFocus', () => {
   const { heading } = _makePanel();
   const focused = _trackFocus(heading);

   document.activeElement = document.body;
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, []);
});


test('Test_RestoreAfterPanelRefresh_TestMatchingVisibleKey_ExpectControlFocused', () => {
   const { visibleView } = _makePanel();
   const button = _keyedButton(ItineraryPanelFocus.KEY_UNSCHEDULE_ALL);
   const focused = _trackFocus(button);

   visibleView.appendChild(button);
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_UNSCHEDULE_ALL);
   document.activeElement = document.body;
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, [button]);
   assert.equal(ItineraryPanelFocus.requestedKey, null);
});


test('Test_RestoreAfterPanelRefresh_TestHiddenDuplicate_ExpectVisibleControlFocused', () => {
   const { visibleView, hiddenView } = _makePanel();
   const hiddenButton = _keyedButton(ItineraryPanelFocus.KEY_SCHEDULE_ITEM);
   const visibleButton = _keyedButton(ItineraryPanelFocus.KEY_SCHEDULE_ITEM);
   const hiddenFocused = _trackFocus(hiddenButton);
   const visibleFocused = _trackFocus(visibleButton);

   hiddenView.appendChild(hiddenButton);
   visibleView.appendChild(visibleButton);
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_SCHEDULE_ITEM);
   document.activeElement = document.body;
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(hiddenFocused, []);
   assert.deepEqual(visibleFocused, [visibleButton]);
});


test('Test_RestoreAfterPanelRefresh_TestMissingKey_ExpectHeadingFocused', () => {
   const { heading } = _makePanel();
   const focused = _trackFocus(heading);

   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ITEM_CHANGED);
   document.activeElement = document.body;
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, [heading]);
   assert.equal(heading.getAttribute('tabindex'), '-1');
});


test('Test_RestoreAfterPanelRefresh_TestDetachedActiveElement_ExpectRestored', () => {
   const { visibleView } = _makePanel();
   const detached = document.createElement('button');
   const button = _keyedButton(ItineraryPanelFocus.KEY_ARRIVAL_TIME);
   const focused = _trackFocus(button);

   visibleView.appendChild(button);
   document.activeElement = detached;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_ARRIVAL_TIME);
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, [button]);
});


test('Test_RestoreAfterPanelRefresh_TestPopupFocus_ExpectNoSteal', () => {
   const { visibleView } = _makePanel();
   const button = _keyedButton(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
   const popup = document.createElement('div');
   const confirmButton = document.createElement('button');
   const focused = _trackFocus(button);

   popup.className = 'tzg-popup';
   popup.appendChild(confirmButton);
   document.body.appendChild(popup);
   popup.parentElement = document.body;
   visibleView.appendChild(button);
   document.activeElement = confirmButton;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, []);
});


test('Test_RestoreAfterPanelRefresh_TestOutsidePanel_ExpectNoSteal', () => {
   const { visibleView } = _makePanel();
   const button = _keyedButton(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
   const outside = document.createElement('button');
   const focused = _trackFocus(button);

   visibleView.appendChild(button);
   document.body.appendChild(outside);
   outside.closest = () => null;
   document.activeElement = outside;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_REBUILD_SCHEDULE);
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, []);
});


test('Test_RestoreAfterPanelRefresh_TestFocusInsidePanel_ExpectRestored', () => {
   const { panel, visibleView } = _makePanel();
   const button = _keyedButton(ItineraryPanelFocus.KEY_DEPARTURE_TIME);
   const other = document.createElement('button');
   const focused = _trackFocus(button);

   visibleView.appendChild(button);
   panel.appendChild(other);
   panel.parentElement = document.body;
   document.activeElement = other;
   ItineraryPanelFocus.request(ItineraryPanelFocus.KEY_DEPARTURE_TIME);
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(focused, [button]);
});


test('Test_IsLostFocus_TestBodyAndDocumentElement_ExpectTrue', () => {
   document.documentElement = document.createElement('html');

   const attached = document.createElement('button');

   document.body.appendChild(attached);

   assert.equal(ItineraryPanelFocus.isLostFocus(null), true);
   assert.equal(ItineraryPanelFocus.isLostFocus(document.body), true);
   assert.equal(ItineraryPanelFocus.isLostFocus(document.documentElement), true);
   assert.equal(ItineraryPanelFocus.isLostFocus(document.createElement('button')), true);
   assert.equal(ItineraryPanelFocus.isLostFocus(attached), false);
});


test('Test_FocusPanelHeading_TestMissingPanelOrHeading_ExpectNoThrow', () => {
   const originalQuerySelector = document.querySelector;

   document.querySelector = () => null;
   ItineraryPanelFocus.focusPanelHeading();
   document.querySelector = originalQuerySelector;

   const panel = document.querySelector('.itinerary-panel');

   ItineraryPanelFocus.focusPanelHeading();
   assert.equal(panel.querySelector(ItineraryPanelFocus.PANEL_HEADING_SELECTOR), null);
});


test('Test_FindVisibleKeyedControl_TestMissingPanel_ExpectNull', () => {
   const originalQuerySelector = document.querySelector;

   document.querySelector = () => null;
   const match = ItineraryPanelFocus.findVisibleKeyedControl(
      ItineraryPanelFocus.KEY_CLEAR_ITINERARY
   );
   document.querySelector = originalQuerySelector;

   assert.equal(match, null);
   assert.equal(ItineraryPanelFocus.findKeyedControl(null, ItineraryPanelFocus.KEY_CLEAR_ITINERARY), null);
   assert.equal(ItineraryPanelFocus.findKeyedControl({}, ''), null);
   assert.equal(ItineraryPanelFocus.findKeyedControl({}, ItineraryPanelFocus.KEY_CLEAR_ITINERARY), null);
});


test('Test_IsLostFocus_TestBodyWithoutContains_ExpectFalseForElement', () => {
   const originalContains = document.body.contains;
   const element = document.createElement('button');

   document.body.contains = undefined;
   const isLost = ItineraryPanelFocus.isLostFocus(element);
   document.body.contains = originalContains;

   assert.equal(isLost, false);
});


test('Test_RemoveFocusKey_TestBlankParts_ExpectNull', () => {
   assert.equal(ItineraryPanelFocus.removeFocusKey('', 'item-one'), null);
   assert.equal(ItineraryPanelFocus.removeFocusKey('animal', ''), null);
   assert.equal(ItineraryPanelFocus.removeFocusKey(null, 'item-one'), null);
});


test('Test_RemoveFocusKey_TestItem_ExpectPrefixedKey', () => {
   const itemType = 'animal';
   const itemKey = 'item-one';

   assert.equal(
      ItineraryPanelFocus.removeFocusKey(itemType, itemKey),
      `${ItineraryPanelFocus.REMOVE_KEY_PREFIX}${itemType}:${itemKey}`
   );
});


test('Test_RequestRemoveNeighborFocus_TestNextItem_ExpectNextRemoveKey', () => {
   const { visibleView, hiddenView } = _makePanel();
   const firstKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-one');
   const secondKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-two');
   const hiddenKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-hidden');

   visibleView.appendChild(_keyedButton(firstKey));
   visibleView.appendChild(_keyedButton(secondKey));
   hiddenView.appendChild(_keyedButton(hiddenKey));
   ItineraryPanelFocus.requestRemoveNeighborFocus('animal', 'item-one');

   assert.equal(ItineraryPanelFocus.requestedKey, secondKey);
});


test('Test_RequestRemoveNeighborFocus_TestLastItem_ExpectPreviousRemoveKey', () => {
   const { visibleView } = _makePanel();
   const firstKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-one');
   const lastKey = ItineraryPanelFocus.removeFocusKey('attraction', 'item-last');

   visibleView.appendChild(_keyedButton(firstKey));
   visibleView.appendChild(_keyedButton(lastKey));
   ItineraryPanelFocus.requestRemoveNeighborFocus('attraction', 'item-last');

   assert.equal(ItineraryPanelFocus.requestedKey, firstKey);
});


test('Test_RequestRemoveNeighborFocus_TestOnlyItem_ExpectItemChangedKey', () => {
   const { visibleView } = _makePanel();
   const onlyKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-only');

   visibleView.appendChild(_keyedButton(onlyKey));
   ItineraryPanelFocus.requestRemoveNeighborFocus('animal', 'item-only');

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
});


test('Test_RequestRemoveNeighborFocus_TestMissingCurrent_ExpectItemChangedKey', () => {
   const { visibleView } = _makePanel();
   const otherKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-other');

   visibleView.appendChild(_keyedButton(otherKey));
   ItineraryPanelFocus.requestRemoveNeighborFocus('animal', 'item-missing');

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
});


test('Test_RequestRemoveNeighborFocus_TestBlankIdentity_ExpectItemChangedKey', () => {
   ItineraryPanelFocus.requestRemoveNeighborFocus('', 'item-one');

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
});


test('Test_RequestRemoveNeighborFocus_TestChildWithoutChildren_ExpectCurrentFound', () => {
   const { visibleView } = _makePanel();
   const onlyKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-only');
   const button = _keyedButton(onlyKey);

   visibleView.appendChild(button);
   button.children = undefined;
   ItineraryPanelFocus.requestRemoveNeighborFocus('animal', 'item-only');

   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_ITEM_CHANGED);
});


test('Test_FindVisibleRemoveButtons_TestMissingDocumentQuery_ExpectEmpty', () => {
   const originalQuerySelector = document.querySelector;

   document.querySelector = undefined;
   const buttons = ItineraryPanelFocus.findVisibleRemoveButtons();
   document.querySelector = originalQuerySelector;

   assert.deepEqual(buttons, []);
});


test('Test_FindVisibleRemoveButtons_TestPanelWithoutQuerySelectorAll_ExpectEmpty', () => {
   const originalQuerySelector = document.querySelector;

   document.querySelector = () => {
      return {};
   };
   const buttons = ItineraryPanelFocus.findVisibleRemoveButtons();
   document.querySelector = originalQuerySelector;

   assert.deepEqual(buttons, []);
});


test('Test_FindVisibleRemoveButtons_TestNullRootAndNonRemoveKey_ExpectIgnored', () => {
   const { visibleView } = _makePanel();
   const originalQuerySelectorAll = visibleView.parentElement.querySelectorAll;
   const rebuildKey = ItineraryPanelFocus.KEY_REBUILD_SCHEDULE;
   const panel = document.querySelector(ItineraryPanelFocus.PANEL_SELECTOR);

   visibleView.appendChild(_keyedButton(rebuildKey));
   panel.querySelectorAll = (selector) => {
      if (selector === ItineraryPanelFocus.VIEW_SELECTOR) {
         return [null, visibleView];
      }

      return originalQuerySelectorAll.call(panel, selector);
   };
   const buttons = ItineraryPanelFocus.findVisibleRemoveButtons();
   panel.querySelectorAll = originalQuerySelectorAll;

   assert.deepEqual(buttons, []);
});


test('Test_RestoreAfterPanelRefresh_TestRequestedRemoveKeyAfterRerender_ExpectNewButtonFocused', () => {
   const { visibleView, heading } = _makePanel();
   const firstKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-one');
   const secondKey = ItineraryPanelFocus.removeFocusKey('animal', 'item-two');
   const newSecond = _keyedButton(secondKey);
   const headingFocused = _trackFocus(heading);
   const newFocused = _trackFocus(newSecond);

   ItineraryPanelFocus.request(secondKey);
   visibleView.appendChild(_keyedButton(firstKey));
   visibleView.appendChild(newSecond);
   document.activeElement = heading;
   ItineraryPanelFocus.restoreAfterPanelRefresh();

   assert.deepEqual(headingFocused, []);
   assert.deepEqual(newFocused, [newSecond]);
   assert.equal(ItineraryPanelFocus.requestedKey, null);
});


test('Test_FindVisibleKeyedControl_TestSharedHeader_ExpectHeaderControl', () => {
   const { panel } = _makePanel();
   const header = document.createElement('div');
   const editButton = document.createElement('button');

   header.className = 'itin-panel-shared-header';
   ItineraryPanelFocus.assignFocusKey(editButton, ItineraryPanelFocus.KEY_EDIT_ITINERARY);
   header.appendChild(editButton);
   panel.appendChild(header);

   assert.equal(
      ItineraryPanelFocus.findVisibleKeyedControl(ItineraryPanelFocus.KEY_EDIT_ITINERARY),
      editButton
   );
});
