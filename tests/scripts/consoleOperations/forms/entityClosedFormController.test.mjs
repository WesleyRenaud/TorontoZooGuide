import assert from 'node:assert/strict';
import test from 'node:test';

import { EntityClosedFormController } from '../../../../scripts/consoleOperations/forms/entityClosedFormController.js';
import { ConsoleStatusPresenter } from '../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { ControllerHelper } from '../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ApiErrorMessageResolver } from '../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

const BAD_RANGE = 'bad range';
const MUTATION_FAILED = 'mutation failed';
const NEAR_CAFE = 'Near Cafe';

installDomTestHooks();


test('Test_CreateEntityClosedFormController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalValidate = ControllerHelper.validateOptionalDateRange;

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.errorMessage, Strings.loadErrors.entityOptions('Items'));
   };
   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.validateOptionalDateRange = () => null;

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.getFieldValue = originalGet;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.validateOptionalDateRange = originalValidate;
   });

   const entity = NEAR_CAFE;
   const panelEl = { id: 'closed-form' };
   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const entityEl = document.createElement('select');
   const messageEl = document.createElement('input');
   entityEl.value = entity;
   messageEl.value = 'Closed';

   const controller = EntityClosedFormController.createEntityClosedFormController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl: document.createElement('button'),
      panelEl,
      statusEl: {},
      entityEl,
      startDateEl: document.createElement('input'),
      endDateEl: document.createElement('input'),
      messageEl,
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      submitClosedStatus: async (values) => ({ success: true, ...values }),
      successMessage: (result) => Strings.status.closed(result.entity),
      optionsLabel: 'Items',
   });

   await showButtonEl.listeners.click();
   await submitButtonEl.listeners.click();

   assert.deepEqual(activations, [panelEl]);
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.closed(entity) && entry[2] === 'is-success'
      ))
   );

   controller.show();
});


test('Test_CreateEntityClosedFormController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalHide = ControllerHelper.hideConsolePanel;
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
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const entityEl = document.createElement('select');
   let submitImpl = async () => ({ success: false });

   const controller = EntityClosedFormController.createEntityClosedFormController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      entityEl,
      startDateEl: document.createElement('input'),
      endDateEl: document.createElement('input'),
      messageEl: document.createElement('input'),
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      submitClosedStatus: async (values) => submitImpl(values),
      entityLabel: 'Restroom',
   });

   ControllerHelper.getFieldValue = () => '';
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired('Restroom')
      ))
   );

   statuses.length = 0;
   ControllerHelper.getFieldValue = (el) => (el === entityEl ? NEAR_CAFE : '');
   ControllerHelper.validateOptionalDateRange = () => BAD_RANGE;
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === BAD_RANGE));

   statuses.length = 0;
   ControllerHelper.validateOptionalDateRange = () => null;
   submitImpl = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   submitImpl = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);
});


test('Test_CreateEntityClosedFormController_TestNoDateRange_ExpectSkipsDateValidation', async () => {
   const statuses = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalGet = ControllerHelper.getFieldValue;
   const originalReset = ControllerHelper.resetFormFields;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   let validated = false;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ControllerHelper.getFieldValue = () => NEAR_CAFE;
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.validateOptionalDateRange = () => {
      validated = true;
      return 'should not run';
   };

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.getFieldValue = originalGet;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.validateOptionalDateRange = originalValidate;
   });

   const submitButtonEl = document.createElement('button');
   EntityClosedFormController.createEntityClosedFormController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      panelEl: {},
      statusEl: {},
      entityEl: document.createElement('select'),
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      submitClosedStatus: async () => ({ success: true, entity: NEAR_CAFE }),
      successMessage: () => 'closed',
   });

   await submitButtonEl.listeners.click();
   assert.equal(validated, false);
   assert.ok(statuses.some((entry) => entry[1] === 'closed' && entry[2] === 'is-success'));
});
