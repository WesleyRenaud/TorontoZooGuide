import assert from 'node:assert/strict';
import test from 'node:test';

import { UpdateEndController } from '../../../../../scripts/consoleOperations/updates/controllers/updateEndController.js';
import { UpdateOptions } from '../../../../../scripts/consoleOperations/updates/controllers/updateOptions.js';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_01_01 = VisitDateValidator.isoDateString(2026, 1, 1);
const DATE_2026_02_01 = VisitDateValidator.isoDateString(2026, 2, 1);
const MUTATION_FAILED = 'mutation failed';

installDomTestHooks();


test('Test_CreateEndUpdateController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalReload = ControllerHelper.reloadOptions;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateIdentity;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalEnd = ConsoleOperationsClient.endUpdate;

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.loadOptions, UpdateOptions.loadActiveUpdates);
      assert.equal(options.populateOptions, UpdateOptions.populateUpdateDropdown);
   };
   ControllerHelper.reloadOptions = async (options) => {
      options.resetForm?.();
   };
   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   UpdateOptions.getSelectedUpdateIdentity = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
   });
   ControllerHelper.getFieldValue = () => DATE_2026_02_01;
   ControllerHelper.resetFormFields = () => {};
   ConsoleOperationsClient.endUpdate = async (values) => {
      assert.deepEqual(values, {
         title: 'Notice',
         startDate: DATE_2026_01_01,
         endDate: DATE_2026_02_01,
      });
      return { success: true };
   };

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ControllerHelper.reloadOptions = originalReload;
      ConsoleStatusPresenter.setStatus = originalStatus;
      UpdateOptions.getSelectedUpdateIdentity = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleOperationsClient.endUpdate = originalEnd;
   });

   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const controller = UpdateEndController.createEndUpdateController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: { id: 'end-update' },
      statusEl: {},
      updateEl: document.createElement('select'),
      endDateEl: document.createElement('input'),
      activatePanel: () => {},
   });

   await controller.show();
   assert.deepEqual(activations, [{ id: 'end-update' }]);

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.updateEnded && entry[2] === 'is-success'
      ))
   );
});


test('Test_CreateEndUpdateController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateIdentity;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalEnd = ConsoleOperationsClient.endUpdate;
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
      UpdateOptions.getSelectedUpdateIdentity = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.endUpdate = originalEnd;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const controller = UpdateEndController.createEndUpdateController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      updateEl: document.createElement('select'),
      endDateEl: document.createElement('input'),
      activatePanel: () => {},
   });

   UpdateOptions.getSelectedUpdateIdentity = () => ({ title: '', startDate: '' });
   ControllerHelper.getFieldValue = () => '';
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.update)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   UpdateOptions.getSelectedUpdateIdentity = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
   });
   ControllerHelper.getFieldValue = () => DATE_2026_02_01;
   ConsoleOperationsClient.endUpdate = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   ConsoleOperationsClient.endUpdate = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);
});


test('Test_CreateEndUpdateController_TestReloadOptionsThrows_ExpectClearsFields', async () => {
   const resets = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateIdentity;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReload = ControllerHelper.reloadOptions;
   const originalReset = ControllerHelper.resetFormFields;
   const originalEnd = ConsoleOperationsClient.endUpdate;

   ConsoleStatusPresenter.setStatus = () => {};
   UpdateOptions.getSelectedUpdateIdentity = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
   });
   ControllerHelper.getFieldValue = () => DATE_2026_02_01;
   ControllerHelper.reloadOptions = async () => {
      throw new Error('reload failed');
   };
   ControllerHelper.resetFormFields = (...args) => {
      resets.push(args);
   };
   ConsoleOperationsClient.endUpdate = async () => ({ success: true });

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      UpdateOptions.getSelectedUpdateIdentity = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.reloadOptions = originalReload;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleOperationsClient.endUpdate = originalEnd;
   });

   const submitButtonEl = document.createElement('button');

   UpdateEndController.createEndUpdateController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: {},
      statusEl: {},
      updateEl: document.createElement('select'),
      endDateEl: document.createElement('input'),
      activatePanel: () => {},
   });

   await submitButtonEl.listeners.click();
   assert.equal(resets.length, 1);
});
