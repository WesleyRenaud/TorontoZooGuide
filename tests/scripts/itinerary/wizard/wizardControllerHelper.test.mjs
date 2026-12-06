import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelFocus } from '../../../../scripts/itinerary/panel/itineraryPanelFocus.js';
import { WizardControllerHelper } from '../../../../scripts/itinerary/wizard/wizardControllerHelper.js';
import { WizardSelectionStepFactory } from '../../../../scripts/itinerary/wizard/wizardSelectionStepFactory.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks({
   after: () => {
      ItineraryPanelFocus.clear();
   },
});


function _focusable(element) {
   element.focus = () => {
      document.activeElement = element;
   };

   return element;
}


function _makeKeyedEditButton() {
   const panel = document.querySelector(".itinerary-panel");
   const header = document.createElement("div");
   const editButton = _focusable(document.createElement("button"));

   header.className = "itin-panel-shared-header";
   editButton.className = "itin-panel-edit-btn";
   ItineraryPanelFocus.assignFocusKey(editButton, ItineraryPanelFocus.KEY_EDIT_ITINERARY);
   header.appendChild(editButton);
   panel.appendChild(header);
   panel.parentElement = document.body;

   return editButton;
}


test('Test_ClearWizard_TestMount_ExpectChildrenRemoved', () => {
   const mountEl = document.createElement('div');
   mountEl.appendChild(document.createElement('span'));

   WizardControllerHelper.clearWizard(mountEl);

   assert.equal(mountEl.children.length, 0);
});


test('Test_ClearWizard_TestMissingMount_ExpectNoOp', () => {
   const mountEl = null;

   assert.doesNotThrow(() => {
      WizardControllerHelper.clearWizard(mountEl);
   });
});


test('Test_CloseWizard_TestMissingMount_ExpectNoOp', () => {
   const mountEl = undefined;

   assert.doesNotThrow(() => {
      WizardControllerHelper.closeWizard(mountEl);
   });
});


test('Test_CloseWizard_TestMount_ExpectCleared', () => {
   const mountEl = document.createElement('div');
   mountEl.appendChild(document.createElement('span'));

   WizardControllerHelper.closeWizard(mountEl);

   assert.equal(mountEl.children.length, 0);
});


test('Test_LoadDefaultSelectionStepConfigs_TestDefaults_ExpectFactoryConfigs', async () => {
   const expected = WizardSelectionStepFactory.buildWizardSelectionStepConfigs();

   const configs = await WizardControllerHelper.loadDefaultSelectionStepConfigs();

   assert.equal(configs.length, expected.length);
   assert.deepEqual(
      configs.map((config) => config.stepKey),
      expected.map((config) => config.stepKey)
   );
   assert.equal(typeof configs[Position.FIRST].factory, 'function');
});


test('Test_ClearWizardAfterSave_TestFocusLost_ExpectEditButtonFocused', () => {
   const editButton = _makeKeyedEditButton();
   const mountEl = document.createElement('div');
   mountEl.appendChild(document.createElement('span'));
   document.activeElement = document.body;

   WizardControllerHelper.clearWizardAfterSave(mountEl);

   assert.equal(mountEl.children.length, 0);
   assert.equal(document.activeElement, editButton);
   assert.equal(ItineraryPanelFocus.requestedKey, null);
});


test('Test_ClearWizardAfterSave_TestOpenerStillFocused_ExpectRestoreDeferred', () => {
   const editButton = _makeKeyedEditButton();
   editButton.focus();

   WizardControllerHelper.clearWizardAfterSave(document.createElement('div'));

   assert.equal(document.activeElement, editButton);
   assert.equal(ItineraryPanelFocus.requestedKey, ItineraryPanelFocus.KEY_EDIT_ITINERARY);
});
