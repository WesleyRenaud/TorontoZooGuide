import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { RemovedItemsPopupKeepButtonStore } from '../../../../../scripts/itinerary/panel/components/removedItemsPopupKeepButtonStore.js';
import { ItemButtonName } from '../../../../../scripts/shared/itemButtonName.js';
import { Strings } from '../../../../../scripts/strings.js';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const _keepName = (name) => ItemButtonName.fromTemplate(Strings.itinerary.removedItems.keepOrRemoveAria, name);


test('Test_GetKeepOverrideButtonState_TestUnselected_ExpectKeepLabels', () => {
   const isSelected = false;

   const state = RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(isSelected);

   assert.equal(state.selected, isSelected);
   assert.equal(state.textContent, Strings.itinerary.removedItems.keepInItinerary);
   assert.equal(state.title, '');
});


test('Test_GetKeepOverrideButtonState_TestSelected_ExpectRemoveLabels', () => {
   const isSelected = true;

   const state = RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(isSelected);

   assert.equal(state.selected, isSelected);
   assert.equal(state.textContent, Strings.itinerary.dayPlanner.remove);
   assert.equal(state.title, Strings.itinerary.removedItems.removeFromItineraryHint);
});


test('Test_ApplyKeepOverrideButtonState_TestUnselected_ExpectKeepPresentation', () => {
   const button = createDomNode('button', 'itin-removed-keep-btn');
   const name = AFRICAN_LION;
   const state = RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(false);

   RemovedItemsPopupKeepButtonStore.applyKeepOverrideButtonState(button, state, name);

   assert.equal(button.textContent, state.textContent);
   assert.equal(button.getAttribute('aria-pressed'), 'false');
   assert.equal(button.classList.contains('is-selected'), state.selected);
   assert.equal(button.getAttribute('aria-label'), _keepName(name));
});


test('Test_ApplyKeepOverrideButtonState_TestSelected_ExpectRemovePresentation', () => {
   const button = createDomNode('button', 'itin-removed-keep-btn');
   const name = AFRICAN_LION;
   const state = RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(true);

   RemovedItemsPopupKeepButtonStore.applyKeepOverrideButtonState(button, state, name);

   assert.equal(button.textContent, state.textContent);
   assert.equal(button.getAttribute('aria-pressed'), 'true');
   assert.equal(button.classList.contains('is-selected'), state.selected);
   assert.equal(button.title, state.title);
   assert.equal(button.getAttribute('aria-label'), _keepName(name));
});


test('Test_ApplyKeepOverrideButtonState_TestToggle_ExpectSameNameAndFlippedPressed', () => {
   const button = createDomNode('button', 'itin-removed-keep-btn');
   const name = AFRICAN_LION;

   RemovedItemsPopupKeepButtonStore.applyKeepOverrideButtonState(
      button,
      RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(false),
      name
   );
   const nameBeforeToggle = button.getAttribute('aria-label');
   const pressedBeforeToggle = button.getAttribute('aria-pressed');
   RemovedItemsPopupKeepButtonStore.applyKeepOverrideButtonState(
      button,
      RemovedItemsPopupKeepButtonStore.getKeepOverrideButtonState(true),
      name
   );

   assert.equal(button.getAttribute('aria-label'), nameBeforeToggle);
   assert.notEqual(button.getAttribute('aria-pressed'), pressedBeforeToggle);
});
