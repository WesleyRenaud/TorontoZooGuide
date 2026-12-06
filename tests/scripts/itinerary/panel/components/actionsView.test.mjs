import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ActionsView } from '../../../../../scripts/itinerary/panel/components/actionsView.js';
import { ItineraryPanelFocus } from '../../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { Strings } from '../../../../../scripts/strings.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks({
   after: () => {
      document.querySelector('.tzg-confirm')?.__tzgPopupCleanup?.();
      document.querySelector('.tzg-confirm')?.remove();
   },
});


test('Test_MakeActionsBar_TestEditButton_ExpectEditItineraryEvent', () => {
   const dispatched = [];
   globalThis.window.dispatchEvent = (event) => {
      dispatched.push(event.type);
      return true;
   };

   const actionsBar = ActionsView.makeActionsBar();
   const editButton = actionsBar.querySelector('.itin-panel-edit-btn');
   editButton?.click();

   assert.deepEqual(dispatched, ['tzg:editItinerary']);
   assert.equal(editButton?.textContent, Strings.itinerary.actions.editItinerary);
});


test('Test_MakeActionsBar_TestClearConfirm_ExpectOnAfterClear', async () => {
   const cleared = [];
   const onAfterClear = async () => {
      cleared.push('cleared');
   };

   const actionsBar = ActionsView.makeActionsBar({
      onAfterClear,
   });
   actionsBar.querySelector('.itin-panel-clear-btn')?.click();
   const popup = document.querySelector('.tzg-confirm');
   const title = popup?.querySelector('.itin-top-title');
   const confirmButton = popup?.querySelector('.tzg-popup-confirm');
   confirmButton?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.ok(popup);
   assert.equal(title?.textContent, Strings.itinerary.confirmation.clearTitle);
   assert.equal(confirmButton?.textContent, Strings.itinerary.actions.clear);
   assert.deepEqual(cleared, ['cleared']);
});


test('Test_MakeActionsBar_TestEditButton_ExpectEditFocusKey', () => {
   const actionsBar = ActionsView.makeActionsBar();
   const editButton = actionsBar.querySelector('.itin-panel-edit-btn');

   assert.equal(
      editButton.getAttribute(ItineraryPanelFocus.FOCUS_KEY_ATTR),
      ItineraryPanelFocus.KEY_EDIT_ITINERARY
   );
});
