import assert from 'node:assert/strict';
import test from 'node:test';

import { UpdateEditController } from '../../../../../scripts/consoleOperations/updates/controllers/updateEditController.js';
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
const DATE_2026_03_01 = VisitDateValidator.isoDateString(2026, 3, 1);
const MUTATION_FAILED = 'mutation failed';
const UPDATED_DETAILS = 'Updated details';

installDomTestHooks();


test('Test_CreateEditUpdateController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalReload = ControllerHelper.reloadOptions;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateData;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalEdit = ConsoleOperationsClient.editUpdate;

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
   UpdateOptions.getSelectedUpdateData = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
      description: 'Details',
      type: 'info',
      endDate: DATE_2026_02_01,
   });
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.resetFormFields = () => {};
   ConsoleOperationsClient.editUpdate = async (values) => {
      assert.deepEqual(values, {
         title: 'Notice',
         startDate: DATE_2026_01_01,
         description: UPDATED_DETAILS,
         type: 'warning',
         endDate: DATE_2026_03_01,
      });
      return { success: true };
   };

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ControllerHelper.reloadOptions = originalReload;
      ConsoleStatusPresenter.setStatus = originalStatus;
      UpdateOptions.getSelectedUpdateData = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleOperationsClient.editUpdate = originalEdit;
   });

   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const updateEl = document.createElement('select');
   const descriptionEl = document.createElement('input');
   const typeEl = document.createElement('input');
   const endDateEl = document.createElement('input');
   descriptionEl.value = UPDATED_DETAILS;
   typeEl.value = 'warning';
   endDateEl.value = DATE_2026_03_01;

   const controller = UpdateEditController.createEditUpdateController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: { id: 'edit-update' },
      statusEl: {},
      updateEl,
      descriptionEl,
      typeEl,
      endDateEl,
      activatePanel: () => {},
   });

   await controller.show();
   assert.deepEqual(activations, [{ id: 'edit-update' }]);

   await updateEl.listeners.change();
   assert.equal(descriptionEl.value, 'Details');
   assert.equal(typeEl.value, 'info');
   assert.equal(endDateEl.value, DATE_2026_02_01);

   descriptionEl.value = UPDATED_DETAILS;
   typeEl.value = 'warning';
   endDateEl.value = DATE_2026_03_01;
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.updateEdited && entry[2] === 'is-success'
      ))
   );
});


test('Test_CreateEditUpdateController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateData;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalEdit = ConsoleOperationsClient.editUpdate;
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
      UpdateOptions.getSelectedUpdateData = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.editUpdate = originalEdit;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const descriptionEl = document.createElement('input');
   const typeEl = document.createElement('input');
   const endDateEl = document.createElement('input');
   const controller = UpdateEditController.createEditUpdateController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      updateEl: document.createElement('select'),
      descriptionEl,
      typeEl,
      endDateEl,
      activatePanel: () => {},
   });

   UpdateOptions.getSelectedUpdateData = () => ({ title: '', startDate: '' });
   ControllerHelper.getFieldValue = () => '';
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.update)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   UpdateOptions.getSelectedUpdateData = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
   });
   ControllerHelper.getFieldValue = (el) => {
      if (el === descriptionEl) return '';
      if (el === typeEl) return 'info';
      return '';
   };
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.description)
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => {
      if (el === descriptionEl) return 'Details';
      if (el === typeEl) return '';
      return '';
   };
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.type)
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => {
      if (el === descriptionEl) return 'Details';
      if (el === typeEl) return 'info';
      if (el === endDateEl) return VisitDateValidator.isoDateString(2025, 1, 1);
      return '';
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.validation.endDateBeforeStartDate));

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => {
      if (el === descriptionEl) return 'Details';
      if (el === typeEl) return 'info';
      if (el === endDateEl) return DATE_2026_02_01;
      return '';
   };
   ConsoleOperationsClient.editUpdate = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   ConsoleOperationsClient.editUpdate = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);

   UpdateOptions.getSelectedUpdateData = () => ({
      description: 'Ignored',
      type: 'info',
      endDate: DATE_2026_02_01,
   });
   const updateEl = document.createElement('select');
   UpdateEditController.createEditUpdateController({
      showButtonEl: document.createElement('button'),
      submitButtonEl: document.createElement('button'),
      cancelButtonEl: document.createElement('button'),
      panelEl: {},
      statusEl: {},
      updateEl,
      descriptionEl: null,
      typeEl: {},
      endDateEl: document.createElement('input'),
      activatePanel: () => {},
   });
   await updateEl.listeners.change();
});


test('Test_CreateEditUpdateController_TestReloadOptionsThrows_ExpectClearsFields', async () => {
   const resets = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalIdentity = UpdateOptions.getSelectedUpdateData;
   const originalGetField = ControllerHelper.getFieldValue;
   const originalReload = ControllerHelper.reloadOptions;
   const originalReset = ControllerHelper.resetFormFields;
   const originalEdit = ConsoleOperationsClient.editUpdate;

   ConsoleStatusPresenter.setStatus = () => {};
   UpdateOptions.getSelectedUpdateData = () => ({
      title: 'Notice',
      startDate: DATE_2026_01_01,
   });
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.reloadOptions = async () => {
      throw new Error('reload failed');
   };
   ControllerHelper.resetFormFields = (...args) => {
      resets.push(args);
   };
   ConsoleOperationsClient.editUpdate = async () => ({ success: true });

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      UpdateOptions.getSelectedUpdateData = originalIdentity;
      ControllerHelper.getFieldValue = originalGetField;
      ControllerHelper.reloadOptions = originalReload;
      ControllerHelper.resetFormFields = originalReset;
      ConsoleOperationsClient.editUpdate = originalEdit;
   });

   const submitButtonEl = document.createElement('button');
   const descriptionEl = document.createElement('input');
   const typeEl = document.createElement('input');
   descriptionEl.value = 'Details';
   typeEl.value = 'info';

   UpdateEditController.createEditUpdateController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: {},
      statusEl: {},
      updateEl: document.createElement('select'),
      descriptionEl,
      typeEl,
      endDateEl: document.createElement('input'),
      activatePanel: () => {},
   });

   await submitButtonEl.listeners.click();
   assert.equal(resets.length, 1);
});
