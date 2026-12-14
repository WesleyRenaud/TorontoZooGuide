import assert from 'node:assert/strict';
import test from 'node:test';

import { RemoveRestroomController } from '../../../../../scripts/consoleOperations/restrooms/controllers/removeRestroomController.js';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

const MUTATION_FAILED = 'mutation failed';
const NEAR_CAFE = 'Near Cafe';

installDomTestHooks();


test('Test_CreateRemoveRestroomAlertController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalReload = ControllerHelper.reloadOptions;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalRemove = ConsoleOperationsClient.removeRestroomAlert;

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.loadOptions, ConsoleOptionsLoader.loadAlertRestrooms);
      assert.equal(options.populateOptions, ConsoleDropdownPopulator.populateRestroomDropdown);
   };
   ControllerHelper.reloadOptions = async () => {};
   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   const restroom = NEAR_CAFE;
   ControllerHelper.getFieldValue = () => restroom;
   ControllerHelper.resetFormFields = () => {};
   ConsoleOperationsClient.removeRestroomAlert = async (payload) => {
      assert.deepEqual(payload, { restroom });
      return { success: true, restroom };
   };

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ControllerHelper.reloadOptions = originalReload;
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.getFieldValue = originalGet;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleOperationsClient.removeRestroomAlert = originalRemove;
   });

   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const controller = RemoveRestroomController.createRemoveRestroomAlertController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: { id: 'remove-restroom' },
      statusEl: {},
      restroomEl: document.createElement('select'),
      activatePanel: () => {},
   });

   await controller.show();
   assert.deepEqual(activations, [{ id: 'remove-restroom' }]);

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.restroomAlertRemoved({ restroom }) && entry[2] === 'is-success'
      ))
   );
});


test('Test_CreateRemoveRestroomAlertController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalRemove = ConsoleOperationsClient.removeRestroomAlert;
   const originalResolve = ApiErrorMessageResolver.resolveConsoleMutationError;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.hideConsolePanel = (args) => {
      hides.push(args);
   };
   ApiErrorMessageResolver.resolveConsoleMutationError = () => MUTATION_FAILED;

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.getFieldValue = originalGet;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.removeRestroomAlert = originalRemove;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const controller = RemoveRestroomController.createRemoveRestroomAlertController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      restroomEl: document.createElement('select'),
      activatePanel: () => {},
   });

   ControllerHelper.getFieldValue = () => '';
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.restroom)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = () => NEAR_CAFE;
   ConsoleOperationsClient.removeRestroomAlert = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   ConsoleOperationsClient.removeRestroomAlert = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);
});
