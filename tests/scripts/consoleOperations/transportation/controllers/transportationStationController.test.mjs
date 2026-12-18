import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { TransportationStationController } from '../../../../../scripts/consoleOperations/transportation/controllers/transportationStationController.js';
import { Strings } from '../../../../../scripts/strings.js';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

const BAD_RANGE = 'bad range';
const DATE_2026_06_01 = VisitDateValidator.isoDateString(2026, 6, 1);
const DATE_2026_06_30 = VisitDateValidator.isoDateString(2026, 6, 30);
const MUTATION_FAILED = 'mutation failed';
const STATION_NAME = 'Hub';
const TRANSPORTATION_NAME = 'Zoomobile';
const CLOSURE_MESSAGE = 'Closed for maintenance.';

installDomTestHooks();


test('Test_CreateTransportationStationClosedController_TestShowAndChangeAndSubmitSuccess_ExpectResetAndPayload', async () => {
   const statuses = [];
   const activations = [];
   const populatedTransportations = [];
   const populatedStations = [];
   const payloads = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalLoadTransportations = ConsoleOptionsLoader.loadTransportations;
   const originalLoadStations = ConsoleOptionsLoader.loadTransportationStations;
   const originalPopTransportations = ConsoleDropdownPopulator.populateTransportationDropdown;
   const originalPopStations = ConsoleDropdownPopulator.populateTransportationStationDropdown;
   const originalSetClosed = ConsoleOperationsClient.setTransportationStationClosed;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ConsoleOptionsLoader.loadTransportations = async () => [TRANSPORTATION_NAME];
   ConsoleOptionsLoader.loadTransportationStations = async (transportation) => {
      assert.equal(transportation, TRANSPORTATION_NAME);
      return [STATION_NAME];
   };
   ConsoleDropdownPopulator.populateTransportationDropdown = (el, items) => {
      populatedTransportations.push({ el, items });
   };
   ConsoleDropdownPopulator.populateTransportationStationDropdown = (el, items) => {
      populatedStations.push({ el, items });
   };
   ConsoleOperationsClient.setTransportationStationClosed = async (payload) => {
      payloads.push(payload);
      return { success: true, transportation_station: STATION_NAME };
   };

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ConsoleOptionsLoader.loadTransportations = originalLoadTransportations;
      ConsoleOptionsLoader.loadTransportationStations = originalLoadStations;
      ConsoleDropdownPopulator.populateTransportationDropdown = originalPopTransportations;
      ConsoleDropdownPopulator.populateTransportationStationDropdown = originalPopStations;
      ConsoleOperationsClient.setTransportationStationClosed = originalSetClosed;
   });

   const showButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const transportationStationEl = document.createElement('select');
   const startDateEl = document.createElement('input');
   const endDateEl = document.createElement('input');
   const messageEl = document.createElement('textarea');
   const panelEl = { id: 'closed-panel' };

   const controller = TransportationStationController.createTransportationStationClosedController({
      showButtonEl,
      panelEl,
      cancelButtonEl,
      submitButtonEl,
      statusEl: {},
      transportationEl,
      transportationStationEl,
      startDateEl,
      endDateEl,
      messageEl,
      activatePanel: (panel) => {
         activations.push(panel);
      },
   });

   controller.show();
   assert.deepEqual(activations, [panelEl]);

   activations.length = 0;
   await showButtonEl.listeners.click();
   assert.deepEqual(activations, [panelEl]);
   assert.deepEqual(populatedTransportations, [{ el: transportationEl, items: [TRANSPORTATION_NAME] }]);
   assert.deepEqual(populatedStations, [{ el: transportationStationEl, items: [] }]);

   populatedStations.length = 0;
   transportationEl.value = '';
   await transportationEl.listeners.change();
   assert.deepEqual(populatedStations, [{ el: transportationStationEl, items: [] }]);

   populatedStations.length = 0;
   transportationEl.value = TRANSPORTATION_NAME;
   await transportationEl.listeners.change();
   assert.deepEqual(populatedStations, [
      { el: transportationStationEl, items: [] },
      { el: transportationStationEl, items: [STATION_NAME] },
   ]);

   transportationStationEl.value = STATION_NAME;
   startDateEl.value = DATE_2026_06_01;
   endDateEl.value = DATE_2026_06_30;
   messageEl.value = CLOSURE_MESSAGE;

   await submitButtonEl.listeners.click();
   assert.deepEqual(payloads, [{
      transportation: TRANSPORTATION_NAME,
      transportationStation: STATION_NAME,
      startDate: DATE_2026_06_01,
      endDate: DATE_2026_06_30,
      message: CLOSURE_MESSAGE,
   }]);
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.closed(STATION_NAME)
         && entry[2] === 'is-success'
      ))
   );
   assert.equal(transportationEl.value, '');
   assert.equal(transportationStationEl.value, '');
});


test('Test_CreateTransportationStationClosedController_TestValidationAndErrors_ExpectErrorStatuses', async () => {
   const statuses = [];
   const hides = [];
   const payloads = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalLoadStations = ConsoleOptionsLoader.loadTransportationStations;
   const originalPopStations = ConsoleDropdownPopulator.populateTransportationStationDropdown;
   const originalValidate = ControllerHelper.validateOptionalDateRange;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalSetClosed = ConsoleOperationsClient.setTransportationStationClosed;
   const originalResolve = ApiErrorMessageResolver.resolveConsoleMutationError;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ConsoleDropdownPopulator.populateTransportationStationDropdown = () => {};
   ControllerHelper.hideConsolePanel = (args) => {
      hides.push(args);
   };
   ApiErrorMessageResolver.resolveConsoleMutationError = () => MUTATION_FAILED;

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ConsoleOptionsLoader.loadTransportationStations = originalLoadStations;
      ConsoleDropdownPopulator.populateTransportationStationDropdown = originalPopStations;
      ControllerHelper.validateOptionalDateRange = originalValidate;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.setTransportationStationClosed = originalSetClosed;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const cancelButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const transportationStationEl = document.createElement('select');

   const controller = TransportationStationController.createTransportationStationClosedController({
      panelEl: {},
      cancelButtonEl,
      submitButtonEl,
      statusEl: {},
      transportationEl,
      transportationStationEl,
      startDateEl: document.createElement('input'),
      endDateEl: document.createElement('input'),
      messageEl: document.createElement('textarea'),
   });

   controller.show();

   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.transportation)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   transportationEl.value = TRANSPORTATION_NAME;
   ConsoleOptionsLoader.loadTransportationStations = async () => {
      throw new Error('load failed');
   };
   await transportationEl.listeners.change();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.loadErrors.entityOptions(Strings.entityLabels.transportationStations)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   await submitButtonEl.listeners.click();
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.validation.entityRequired(Strings.entityLabels.transportationStation)
         && entry[2] === 'is-error'
      ))
   );

   statuses.length = 0;
   transportationStationEl.value = STATION_NAME;
   ControllerHelper.validateOptionalDateRange = () => BAD_RANGE;
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === BAD_RANGE && entry[2] === 'is-error'));

   statuses.length = 0;
   ControllerHelper.validateOptionalDateRange = () => null;
   ConsoleOperationsClient.setTransportationStationClosed = async (payload) => {
      payloads.push(payload);
      return { success: false };
   };
   await submitButtonEl.listeners.click();
   assert.deepEqual(payloads, [{
      transportation: TRANSPORTATION_NAME,
      transportationStation: STATION_NAME,
      startDate: null,
      endDate: null,
      message: '',
   }]);
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED && entry[2] === 'is-error'));

   statuses.length = 0;
   ConsoleOperationsClient.setTransportationStationClosed = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed && entry[2] === 'is-error'));

   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 1);

   const emptyController = TransportationStationController.createTransportationStationClosedController();
   emptyController.hide();
   assert.equal(hides.length, 2);
});
