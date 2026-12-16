import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { AnimalExhibitAutofillController } from '../../../../../scripts/consoleOperations/animals/controllers/animalExhibitAutofillController.js';
import { AnimalOffController } from '../../../../../scripts/consoleOperations/animals/controllers/animalOffController.js';
import { UpdateOptions } from '../../../../../scripts/consoleOperations/updates/controllers/updateOptions.js';
import { AnimalViewingScopeController } from '../../../../../scripts/consoleOperations/animals/controllers/animalViewingScopeController.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_01 = VisitDateValidator.isoDateString(2026, 6, 1);
const MALE_HERD = 'Male Herd';
const VET_CARE = 'Vet care';

installDomTestHooks();

function _restore(originals) {
   ControllerHelper.loadOptionsAndShowPanel = originals.load;
   ControllerHelper.getFieldValue = originals.get;
   ControllerHelper.resetFormFields = originals.reset;
   ControllerHelper.validateOptionalDateRange = originals.validate;
   ControllerHelper.hideConsolePanel = originals.hide;
   ConsoleStatusPresenter.setStatus = originals.status;
   AnimalViewingScopeController.createAnimalViewingScopeControl = originals.scope;
   AnimalExhibitAutofillController.createAnimalExhibitAutofillController = originals.autofill;
   ConsoleOperationsClient.setAnimalOffDisplay = originals.set;
   ApiErrorMessageResolver.resolveConsoleMutationError = originals.resolve;
}

function _installBaseStubs({
   statuses = [],
   activations = [],
   hides = [],
   resets = [],
   autofillArgs = [],
   viewingScopes = [MALE_HERD],
} = {}) {
   const originals = {
      load: ControllerHelper.loadOptionsAndShowPanel,
      get: ControllerHelper.getFieldValue,
      reset: ControllerHelper.resetFormFields,
      validate: ControllerHelper.validateOptionalDateRange,
      hide: ControllerHelper.hideConsolePanel,
      status: ConsoleStatusPresenter.setStatus,
      scope: AnimalViewingScopeController.createAnimalViewingScopeControl,
      autofill: AnimalExhibitAutofillController.createAnimalExhibitAutofillController,
      set: ConsoleOperationsClient.setAnimalOffDisplay,
      resolve: ApiErrorMessageResolver.resolveConsoleMutationError,
   };

   ControllerHelper.loadOptionsAndShowPanel = async (options) => {
      activations.push(options.panelEl);
      assert.equal(options.loadOptions, ConsoleOptionsLoader.loadExhibits);
      assert.equal(options.populateOptions, ConsoleDropdownPopulator.populateExhibitDropdown);
   };
   ControllerHelper.getFieldValue = (el) => el?.value ?? '';
   ControllerHelper.resetFormFields = () => {};
   ControllerHelper.validateOptionalDateRange = () => null;
   ControllerHelper.hideConsolePanel = (args) => {
      hides.push(args);
   };
   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   AnimalViewingScopeController.createAnimalViewingScopeControl = () => ({
      reset: () => {
         resets.push(true);
      },
      refresh: async () => {},
      selectedEnclosureNames: () => viewingScopes,
   });
   AnimalExhibitAutofillController.createAnimalExhibitAutofillController = (args) => {
      autofillArgs.push(args);
      return originals.autofill(args);
   };

   return originals;
}

function _createController({
   panelEl = { id: 'animal-off' },
   species = 'Lion',
   exhibit = 'Savanna',
   startDate = DATE_2026_06_01,
   message = VET_CARE,
   closureUpdateEl,
   createController = AnimalOffController.createAnimalOffDisplayController,
} = {}) {
   const submitButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const speciesEl = document.createElement('input');
   const exhibitEl = document.createElement('select');
   const startDateEl = document.createElement('input');
   const endDateEl = document.createElement('input');
   const messageEl = document.createElement('input');
   speciesEl.value = species;
   exhibitEl.value = exhibit;
   startDateEl.value = startDate;
   messageEl.value = message;

   const controller = createController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      cancelButtonEl,
      panelEl,
      statusEl: {},
      speciesEl,
      exhibitEl,
      viewingScopeEl: document.createElement('select'),
      startDateEl,
      endDateEl,
      messageEl,
      closureUpdateEl,
      activatePanel: () => {},
   });

   return {
      controller,
      submitButtonEl,
      cancelButtonEl,
      speciesEl,
      exhibitEl,
      startDateEl,
      endDateEl,
      panelEl,
   };
}


test('Test_CreateAnimalOffDisplayController_TestShow_ExpectPanelActivated', async () => {
   const activations = [];
   const autofillArgs = [];
   const originals = _installBaseStubs({ activations, autofillArgs });
   const panelEl = { id: 'animal-off' };

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { controller } = _createController({ panelEl });

   await controller.show();

   assert.deepEqual(activations, [panelEl]);
   assert.equal(autofillArgs[Position.FIRST].loadExhibits, ConsoleOptionsLoader.loadExhibits);
   assert.equal(autofillArgs[Position.FIRST].loadExhibitsForSpecies, ConsoleOptionsLoader.loadExhibitsForSpecies);
});


test('Test_CreateAnimalOffDisplayController_TestSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const resets = [];
   const species = 'Lion';
   const exhibit = 'Savanna';
   const viewingScopes = [MALE_HERD];
   const startDate = DATE_2026_06_01;
   const message = VET_CARE;
   const originals = _installBaseStubs({ statuses, resets, viewingScopes });
   const originalLoadUpdates = UpdateOptions.loadActiveUpdates;
   UpdateOptions.loadActiveUpdates = async () => [];

   ConsoleOperationsClient.setAnimalOffDisplay = async (payload) => {
      assert.deepEqual(payload, {
         species,
         exhibit,
         viewingScopes,
         startDate,
         endDate: null,
         message,
         isOffDisplayForSeason: false,
         closureUpdateTitle: null,
         closureUpdateStartDate: null,
      });
      return { success: true, species, exhibit };
   };

   using cleanup = deferCleanup(() => {
      UpdateOptions.loadActiveUpdates = originalLoadUpdates;
      _restore(originals);
   });

   const { submitButtonEl } = _createController({
      species,
      exhibit,
      startDate,
      message,
      closureUpdateEl: document.createElement('select'),
   });

   await submitButtonEl.listeners.click();

   assert.ok(
      statuses.some((entry) => (
         entry[Position.SECOND] === Strings.status.animalOffDisplay({ species, exhibit })
         && entry[Position.THIRD] === 'is-success'
      ))
   );
   assert.ok(resets.length >= 1);
});


test('Test_CreateAnimalOffDisplayController_TestClosureUpdate_ExpectUpdateDates', async () => {
   const statuses = [];
   const payloads = [];
   const species = 'Lion';
   const exhibit = 'Savanna';
   const viewingScopes = [MALE_HERD];
   const title = 'Savanna reno';
   const startDate = VisitDateValidator.isoDateString(2026, 11, 1);
   const endDate = VisitDateValidator.isoDateString(2027, 3, 1);
   const option = {
      dataset: {
         title,
         startDate,
         endDate,
      },
   };
   const closureUpdateEl = {
      tagName: 'DIV',
      selectedOptions: [option],
      listeners: {},
      addEventListener(name, handler) {
         this.listeners[name] = handler;
      },
   };
   const originals = _installBaseStubs({ statuses, viewingScopes });
   const originalLoad = UpdateOptions.loadActiveUpdates;
   UpdateOptions.loadActiveUpdates = async () => [];
   ConsoleOperationsClient.setAnimalOffDisplay = async (payload) => {
      payloads.push(payload);
      return { success: true, species, exhibit };
   };

   using cleanup = deferCleanup(() => {
      UpdateOptions.loadActiveUpdates = originalLoad;
      _restore(originals);
   });

   const { submitButtonEl, startDateEl, endDateEl } = _createController({
      species,
      exhibit,
      closureUpdateEl,
   });

   closureUpdateEl.listeners.change();

   assert.equal(startDateEl.disabled, true);
   assert.equal(startDateEl.value, startDate);
   assert.equal(endDateEl.disabled, true);
   assert.equal(endDateEl.value, endDate);

   await submitButtonEl.listeners.click();

   assert.deepEqual(payloads, [{
      species,
      exhibit,
      viewingScopes,
      startDate,
      endDate,
      message: VET_CARE,
      isOffDisplayForSeason: false,
      closureUpdateTitle: title,
      closureUpdateStartDate: startDate,
   }]);
});


test('Test_CreateAnimalOffDisplayController_TestMissingSpecies_ExpectErrorStatus', async () => {
   const statuses = [];
   const originals = _installBaseStubs({ statuses });

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { submitButtonEl } = _createController({ species: '', exhibit: '' });
   ControllerHelper.getFieldValue = () => '';

   await submitButtonEl.listeners.click();

   assert.ok(
      statuses.some((entry) => (
         entry[Position.SECOND] === Strings.validation.entityRequired(Strings.labels.species)
      ))
   );
});


test('Test_CreateAnimalOffDisplayController_TestMissingExhibit_ExpectErrorStatus', async () => {
   const statuses = [];
   const species = 'Lion';
   const originals = _installBaseStubs({ statuses });

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { submitButtonEl, speciesEl } = _createController({ species, exhibit: '' });
   ControllerHelper.getFieldValue = (el) => (el === speciesEl ? species : '');

   await submitButtonEl.listeners.click();

   assert.ok(
      statuses.some((entry) => (
         entry[Position.SECOND] === Strings.validation.entityRequired(Strings.entityLabels.exhibit)
      ))
   );
});


test('Test_CreateAnimalOffDisplayController_TestInvalidDateRange_ExpectErrorStatus', async () => {
   const statuses = [];
   const badRange = 'bad range';
   const originals = _installBaseStubs({ statuses });
   ControllerHelper.validateOptionalDateRange = () => badRange;

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { submitButtonEl } = _createController();

   await submitButtonEl.listeners.click();

   assert.ok(statuses.some((entry) => entry[Position.SECOND] === badRange));
});


test('Test_CreateAnimalOffDisplayController_TestMutationFailure_ExpectErrorStatus', async () => {
   const statuses = [];
   const mutationFailed = 'mutation failed';
   const originals = _installBaseStubs({ statuses });
   ApiErrorMessageResolver.resolveConsoleMutationError = () => mutationFailed;
   ConsoleOperationsClient.setAnimalOffDisplay = async () => ({ success: false });

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { submitButtonEl } = _createController();

   await submitButtonEl.listeners.click();

   assert.ok(statuses.some((entry) => entry[Position.SECOND] === mutationFailed));
});


test('Test_CreateAnimalOffDisplayController_TestNetworkError_ExpectRequestFailed', async () => {
   const statuses = [];
   const originals = _installBaseStubs({ statuses });
   ConsoleOperationsClient.setAnimalOffDisplay = async () => {
      throw new Error('network');
   };

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { submitButtonEl } = _createController();

   await submitButtonEl.listeners.click();

   assert.ok(statuses.some((entry) => entry[Position.SECOND] === Strings.common.requestFailed));
});


test('Test_CreateAnimalOffDisplayController_TestHideAndCancel_ExpectPanelHidden', () => {
   const hides = [];
   const originals = _installBaseStubs({ hides });

   using cleanup = deferCleanup(() => {
      _restore(originals);
   });

   const { controller, cancelButtonEl } = _createController();

   controller.hide();
   cancelButtonEl.listeners.click();

   assert.equal(hides.length, 2);
});


test('Test_CreateAnimalOffDisplayForSeasonController_TestSubmitSuccess_ExpectSeasonPayloadAndStatus', async (t) => {
   const statuses = [];
   const payloads = [];
   const species = TestPlaces.animals.MARABOU_STORK;
   const exhibit = TestPlaces.exhibits.AFRICA_SAVANNA;
   const viewingScopes = ['White Rhino Viewing'];
   const startDate = VisitDateValidator.isoDateString(2026, 10, 5);
   const originals = _installBaseStubs({ statuses, viewingScopes });
   t.after(() => _restore(originals));
   ConsoleOperationsClient.setAnimalOffDisplay = async (payload) => {
      payloads.push(payload);
      return { success: true, species, exhibit };
   };
   const { submitButtonEl } = _createController({
      species,
      exhibit,
      startDate,
      message: '',
      createController: AnimalOffController.createAnimalOffDisplayForSeasonController,
   });

   await submitButtonEl.listeners.click();

   assert.deepEqual(payloads, [{
      species,
      exhibit,
      viewingScopes,
      startDate,
      endDate: null,
      message: '',
      isOffDisplayForSeason: true,
   }]);
   assert.ok(
      statuses.some((entry) => (
         entry[Position.SECOND] === Strings.status.animalOffDisplayForSeason({ species, exhibit })
         && entry[Position.THIRD] === 'is-success'
      ))
   );
});
