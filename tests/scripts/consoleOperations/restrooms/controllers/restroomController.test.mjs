import assert from 'node:assert/strict';
import test from 'node:test';

import { RestroomController } from '../../../../../scripts/consoleOperations/restrooms/controllers/restroomController.js';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const BAD_RANGE = 'bad range';
const MUTATION_FAILED = 'mutation failed';
const NEAR_CAFE = 'Near Cafe';
const OUT_OF_ORDER = 'Out of order';

installDomTestHooks();


test('Test_CreateRestroomAlertController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalReload = ControllerHelper.reloadOptions;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalSet = ConsoleOperationsClient.setRestroomAlert;

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.loadOptions, ConsoleOptionsLoader.loadRestrooms);
      assert.equal(options.populateOptions, ConsoleDropdownPopulator.populateRestroomDropdown);
   };
   ControllerHelper.reloadOptions = async () => {};
   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   const restroom = NEAR_CAFE;
   const alertStartDate = VisitDateValidator.isoDateString(2026, 6, 1);
   const message = OUT_OF_ORDER;
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.validateOptionalDateRange = () => null;
   ConsoleOperationsClient.setRestroomAlert = async (payload) => {
      assert.deepEqual(payload, {
         restroom,
         alertStartDate,
         alertEndDate: null,
         message,
      });
      return { success: true, restroom };
   };

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ControllerHelper.reloadOptions = originalReload;
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.getFieldValue = originalGet;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.validateOptionalDateRange = originalValidate;
      ConsoleOperationsClient.setRestroomAlert = originalSet;
   });

   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const restroomEl = document.createElement('select');
   const startDateEl = document.createElement('input');
   const messageEl = document.createElement('input');
   restroomEl.value = restroom;
   startDateEl.value = alertStartDate;
   messageEl.value = message;

   const controller = RestroomController.createRestroomAlertController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl: { id: 'restroom-alert' },
      statusEl: {},
      restroomEl,
      startDateEl,
      endDateEl: document.createElement('input'),
      messageEl,
      activatePanel: () => {},
   });

   await controller.show();
   assert.deepEqual(activations, [{ id: 'restroom-alert' }]);

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.restroomAlertSaved({ restroom }) && entry[2] === 'is-success'
      ))
   );
});


test('Test_CreateRestroomAlertController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalSet = ConsoleOperationsClient.setRestroomAlert;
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
      ControllerHelper.validateOptionalDateRange = originalValidate;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.setRestroomAlert = originalSet;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const restroomEl = document.createElement('select');
   const messageEl = document.createElement('input');
   const controller = RestroomController.createRestroomAlertController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      restroomEl,
      startDateEl: document.createElement('input'),
      endDateEl: document.createElement('input'),
      messageEl,
      activatePanel: () => {},
   });

   ControllerHelper.getFieldValue = () => '';
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.restroom)
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => (el === restroomEl ? NEAR_CAFE : '');
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.alertMessage)
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => {
      if (el === restroomEl) return NEAR_CAFE;
      if (el === messageEl) return OUT_OF_ORDER;
      return '';
   };
   ControllerHelper.validateOptionalDateRange = () => BAD_RANGE;
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === BAD_RANGE));

   statuses.length = 0;
   ControllerHelper.validateOptionalDateRange = () => null;
   ConsoleOperationsClient.setRestroomAlert = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   ConsoleOperationsClient.setRestroomAlert = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);
});
