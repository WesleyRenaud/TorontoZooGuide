import assert from 'node:assert/strict';
import test from 'node:test';

import { TransportationRouteController } from '../../../../../scripts/consoleOperations/transportation/controllers/transportationRouteController.js';
import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';

const BAD_RANGE = 'bad range';
const DATE_2026_06_01 = VisitDateValidator.isoDateString(2026, 6, 1);
const DATE_2026_06_30 = VisitDateValidator.isoDateString(2026, 6, 30);
const MUTATION_FAILED = 'mutation failed';
const TRANSPORTATION_NAME = 'Zoomobile';

installDomTestHooks();


test('Test_CreateTransportationRouteController_TestShowAndSubmitSuccess_ExpectStatus', async () => {
   const statuses = [];
   const activations = [];
   const populated = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalLoadTransportations = ConsoleOptionsLoader.loadTransportations;
   const originalPopTransportations = ConsoleDropdownPopulator.populateTransportationDropdown;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalSet = ConsoleOperationsClient.setCurrentTransportationRoute;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ConsoleOptionsLoader.loadTransportations = async () => [TRANSPORTATION_NAME];
   ConsoleDropdownPopulator.populateTransportationDropdown = (el, items) => {
      populated.push({ el, items });
   };
   ControllerHelper.validateOptionalDateRange = () => null;
   ConsoleOperationsClient.setCurrentTransportationRoute = async (payload) => {
      assert.deepEqual(payload, {
         transportation: TRANSPORTATION_NAME,
         route: 'summer',
         startDate: DATE_2026_06_01,
         endDate: DATE_2026_06_30,
      });
      return { success: true, route: 'summer' };
   };

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ConsoleOptionsLoader.loadTransportations = originalLoadTransportations;
      ConsoleDropdownPopulator.populateTransportationDropdown = originalPopTransportations;
      ControllerHelper.validateOptionalDateRange = originalValidate;
      ConsoleOperationsClient.setCurrentTransportationRoute = originalSet;
   });

   const showButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const startDateEl = document.createElement('input');
   const endDateEl = document.createElement('input');
   const summerRouteEl = document.createElement('input');
   const winterRouteEl = document.createElement('input');
   summerRouteEl.type = 'radio';
   winterRouteEl.type = 'radio';

   const controller = TransportationRouteController.createTransportationRouteController({
      showButtonEl,
      submitButtonEl,
      panelEl: { id: 'route-panel' },
      statusEl: {},
      transportationEl,
      startDateEl,
      endDateEl,
      summerRouteEl,
      winterRouteEl,
      activatePanel: (panel) => {
         activations.push(panel);
      },
   });

   await controller.show();
   assert.deepEqual(activations, [{ id: 'route-panel' }]);
   assert.deepEqual(populated, [{ el: transportationEl, items: [TRANSPORTATION_NAME] }]);
   assert.equal(summerRouteEl.checked, true);

   transportationEl.value = TRANSPORTATION_NAME;
   startDateEl.value = DATE_2026_06_01;
   endDateEl.value = DATE_2026_06_30;

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.transportationRouteSet({ route: 'summer' })
         && entry[2] === 'is-success'
      ))
   );
   assert.equal(transportationEl.value, '');
   assert.equal(summerRouteEl.checked, true);
});


test('Test_CreateTransportationRouteController_TestValidationAndFailures_ExpectErrorStatus', async () => {
   const statuses = [];
   const hides = [];
   const payloads = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalSet = ConsoleOperationsClient.setCurrentTransportationRoute;
   const originalResolve = ApiErrorMessageResolver.resolveConsoleMutationError;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ControllerHelper.hideConsolePanel = (args) => {
      hides.push(args);
   };
   ApiErrorMessageResolver.resolveConsoleMutationError = () => MUTATION_FAILED;

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ControllerHelper.validateOptionalDateRange = originalValidate;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.setCurrentTransportationRoute = originalSet;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const summerRouteEl = document.createElement('input');
   const winterRouteEl = document.createElement('input');
   summerRouteEl.checked = false;
   winterRouteEl.checked = false;

   const controller = TransportationRouteController.createTransportationRouteController({
      showButtonEl: document.createElement('button'),
      submitButtonEl,
      panelEl: {},
      statusEl: {},
      transportationEl,
      startDateEl: document.createElement('input'),
      endDateEl: document.createElement('input'),
      summerRouteEl,
      winterRouteEl,
      activatePanel: () => {},
   });

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.transportation)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   transportationEl.value = TRANSPORTATION_NAME;
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.labels.route)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   winterRouteEl.checked = true;
   ControllerHelper.validateOptionalDateRange = () => BAD_RANGE;
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === BAD_RANGE));

   statuses.length = 0;
   ControllerHelper.validateOptionalDateRange = () => null;
   ConsoleOperationsClient.setCurrentTransportationRoute = async (payload) => {
      payloads.push(payload);
      return { success: false };
   };
   await submitButtonEl.listeners.click();
   assert.deepEqual(payloads, [{
      transportation: TRANSPORTATION_NAME,
      route: 'winter',
      startDate: null,
      endDate: null,
   }]);
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED));

   statuses.length = 0;
   ConsoleOperationsClient.setCurrentTransportationRoute = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed));

   controller.hide();
   assert.equal(hides.length, 1);

   const emptyController = TransportationRouteController.createTransportationRouteController();
   emptyController.hide();
   assert.equal(hides.length, 2);
});
