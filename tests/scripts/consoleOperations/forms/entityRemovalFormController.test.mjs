import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { EntityRemovalFormController } from '../../../../scripts/consoleOperations/forms/entityRemovalFormController.js';
import { AnimalExhibitAutofillController } from '../../../../scripts/consoleOperations/animals/controllers/animalExhibitAutofillController.js';
import { ApiErrorMessageResolver } from '../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleStatusPresenter } from '../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const LOAD_FAILED = 'load failed';
const MUTATION_FAILED = 'mutation failed';

installDomTestHooks();


test('Test_CreateEntityRemovalFormController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const originalLoad = ControllerHelper.loadOptionsAndShowPanel;
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalReset = ControllerHelper.resetFormFields;
   const originalHide = ControllerHelper.hideConsolePanel;

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.errorMessage, LOAD_FAILED);
   };
   ConsoleStatusPresenter.setStatus = (...args) => { statuses.push(args); };
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.hideConsolePanel = () => {};

   using cleanup = deferCleanup(() => {
      ControllerHelper.loadOptionsAndShowPanel = originalLoad;
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.hideConsolePanel = originalHide;
   });

   const species = 'Lion';
   const exhibit = 'Savanna';
   const formValues = { species, exhibit };
   const panelEl = { id: 'remove-panel' };
   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const speciesEl = { id: 'species' };
   const exhibitEl = { id: 'exhibit' };

   const controller = EntityRemovalFormController.createEntityRemovalFormController({
      showButtonEl,
      submitButtonEl,
      cancelButtonEl,
      panelEl,
      statusEl: {},
      formFieldEls: [speciesEl, exhibitEl],
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      targetEl: exhibitEl,
      loadErrorMessage: LOAD_FAILED,
      getFormValues: () => formValues,
      validateForm: () => null,
      submitRemoval: async (payload) => {
         assert.deepEqual(payload, formValues);
         return { success: true, species, exhibit };
      },
      successMessage: result => `Removed ${result.species}`,
   });

   await controller.show();
   await submitButtonEl.listeners.click();

   assert.deepEqual(activations, [panelEl]);
   assert.ok(statuses.some((entry) => entry[1] === `Removed ${species}` && entry[2] === 'is-success'));
});


test('Test_CreateEntityRemovalFormController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalReset = ControllerHelper.resetFormFields;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalResolve = ApiErrorMessageResolver.resolveConsoleMutationError;

   ConsoleStatusPresenter.setStatus = (...args) => { statuses.push(args); };
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.hideConsolePanel = (args) => { hides.push(args); };
   ApiErrorMessageResolver.resolveConsoleMutationError = () => MUTATION_FAILED;

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.resetFormFields = originalReset;
      ControllerHelper.hideConsolePanel = originalHide;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   let formValues = { restroom: '' };
   let submitRemoval = async () => ({ success: false });

   const controller = EntityRemovalFormController.createEntityRemovalFormController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl: {},
      statusEl: {},
      formFieldEls: [],
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      targetEl: {},
      loadErrorMessage: Strings.loadErrors.restrooms,
      getFormValues: () => formValues,
      validateForm: ({ restroom }) => (
         restroom
            ? null
            : Strings.validation.entityRequired(Strings.entityLabels.restroom)
      ),
      submitRemoval: (...args) => submitRemoval(...args),
      successMessage: 'done',
   });

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.restroom)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   formValues = { restroom: 'Near Cafe' };
   submitRemoval = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   submitRemoval = async () => { throw new Error('network'); };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 2);
});


test('Test_CreateEntityRemovalFormController_TestReloadOptionsThrows_ExpectClearsFields', async () => {
   const resets = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalReload = ControllerHelper.reloadOptions;
   const originalReset = ControllerHelper.resetFormFields;

   ConsoleStatusPresenter.setStatus = () => {};
   ControllerHelper.reloadOptions = async () => {
      throw new Error('reload failed');
   };
   ControllerHelper.resetFormFields = (...args) => {
      resets.push(args);
   };

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.reloadOptions = originalReload;
      ControllerHelper.resetFormFields = originalReset;
   });

   const submitButtonEl = document.createElement('button');
   const exhibitEl = { id: 'exhibit' };

   EntityRemovalFormController.createEntityRemovalFormController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      panelEl: {},
      statusEl: {},
      formFieldEls: [exhibitEl],
      activatePanel: () => {},
      loadOptions: async () => [],
      populateOptions: () => {},
      targetEl: exhibitEl,
      loadErrorMessage: LOAD_FAILED,
      getFormValues: () => ({ exhibit: 'Savanna' }),
      validateForm: () => null,
      submitRemoval: async () => ({ success: true, exhibit: 'Savanna' }),
      successMessage: 'done',
   });

   await submitButtonEl.listeners.click();
   assert.equal(resets.length, 1);
});


test('Test_CreateEntityRemovalFormController_TestSpeciesLoaders_ExpectAutofillWired', () => {
   const originalAutofill = AnimalExhibitAutofillController.createAnimalExhibitAutofillController;
   const autofillArgs = [];
   const speciesEl = document.createElement('input');
   const exhibitEl = document.createElement('select');
   const loadOptions = async () => [AFRICA_SAVANNA];
   const loadOptionsForSpecies = async () => [AFRICA_SAVANNA];

   AnimalExhibitAutofillController.createAnimalExhibitAutofillController = (args) => {
      autofillArgs.push(args);
      return originalAutofill(args);
   };

   using cleanup = deferCleanup(() => {
      AnimalExhibitAutofillController.createAnimalExhibitAutofillController = originalAutofill;
   });

   EntityRemovalFormController.createEntityRemovalFormController({
      showButtonEl: document.createElement('button'),
      panelEl: {},
      statusEl: {},
      formFieldEls: [speciesEl, exhibitEl],
      activatePanel: () => {},
      loadOptions,
      populateOptions: () => {},
      targetEl: exhibitEl,
      loadErrorMessage: LOAD_FAILED,
      getFormValues: () => ({}),
      validateForm: () => null,
      submitRemoval: async () => ({ success: true }),
      successMessage: 'done',
      speciesEl,
      loadOptionsForSpecies,
   });

   assert.equal(autofillArgs.length, 1);
   assert.equal(autofillArgs[Position.FIRST].loadExhibits, loadOptions);
   assert.equal(autofillArgs[Position.FIRST].loadExhibitsForSpecies, loadOptionsForSpecies);

   autofillArgs.length = 0;
   EntityRemovalFormController.createEntityRemovalFormController({
      showButtonEl: document.createElement('button'),
      panelEl: {},
      statusEl: {},
      formFieldEls: [],
      activatePanel: () => {},
      loadOptions,
      populateOptions: () => {},
      targetEl: exhibitEl,
      loadErrorMessage: LOAD_FAILED,
      getFormValues: () => ({}),
      validateForm: () => null,
      submitRemoval: async () => ({ success: true }),
      successMessage: 'done',
   });
   assert.equal(autofillArgs.length, 0);
});
