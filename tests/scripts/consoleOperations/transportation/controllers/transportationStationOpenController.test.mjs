import assert from 'node:assert/strict';
import test from 'node:test';

import { ConsoleOperationsClient } from '../../../../../scripts/api/consoleOperationsClient.js';
import { ApiErrorMessageResolver } from '../../../../../scripts/consoleOperations/apiErrorMessageResolver.js';
import { ControllerHelper } from '../../../../../scripts/consoleOperations/helpers/controllerHelper.js';
import { ConsoleDropdownPopulator } from '../../../../../scripts/consoleOperations/options/consoleDropdownPopulator.js';
import { ConsoleOptionsLoader } from '../../../../../scripts/consoleOperations/options/consoleOptionsLoader.js';
import { ConsoleStatusPresenter } from '../../../../../scripts/consoleOperations/shell/consoleStatusPresenter.js';
import { TransportationStationOpenController } from '../../../../../scripts/consoleOperations/transportation/controllers/transportationStationOpenController.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';
import { TestPlaces } from '../../../helpers/testPlaces.mjs';

const MAIN_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION;
const MUTATION_FAILED = 'mutation failed';
const TRANSPORTATION_NAME = 'Zoomobile';

installDomTestHooks();


test('Test_CreateTransportationStationOpenController_TestShowAndChangeAndSubmitSuccess_ExpectResetAndPayload', async () => {
   const statuses = [];
   const activations = [];
   const populatedTransportations = [];
   const populatedStations = [];
   const payloads = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalLoadTransportations = ConsoleOptionsLoader.loadTransportations;
   const originalLoadClosedStations = ConsoleOptionsLoader.loadClosedTransportationStations;
   const originalPopTransportations = ConsoleDropdownPopulator.populateTransportationDropdown;
   const originalPopStations = ConsoleDropdownPopulator.populateTransportationStationDropdown;
   const originalSetOpen = ConsoleOperationsClient.setTransportationStationOpen;

   ConsoleStatusPresenter.setStatus = (...args) => {
      statuses.push(args);
   };
   ConsoleOptionsLoader.loadTransportations = async () => [TRANSPORTATION_NAME];
   ConsoleOptionsLoader.loadClosedTransportationStations = async (transportation) => {
      assert.equal(transportation, TRANSPORTATION_NAME);
      return [MAIN_STATION];
   };
   ConsoleDropdownPopulator.populateTransportationDropdown = (el, items) => {
      populatedTransportations.push({ el, items });
   };
   ConsoleDropdownPopulator.populateTransportationStationDropdown = (el, items) => {
      populatedStations.push({ el, items });
   };
   ConsoleOperationsClient.setTransportationStationOpen = async (payload) => {
      payloads.push(payload);
      return { success: true, transportation_station: MAIN_STATION };
   };

   using cleanup = deferCleanup(() => {
      ConsoleStatusPresenter.setStatus = originalStatus;
      ConsoleOptionsLoader.loadTransportations = originalLoadTransportations;
      ConsoleOptionsLoader.loadClosedTransportationStations = originalLoadClosedStations;
      ConsoleDropdownPopulator.populateTransportationDropdown = originalPopTransportations;
      ConsoleDropdownPopulator.populateTransportationStationDropdown = originalPopStations;
      ConsoleOperationsClient.setTransportationStationOpen = originalSetOpen;
   });

   const showButtonEl = document.createElement('button');
   const cancelButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const transportationStationEl = document.createElement('select');
   const panelEl = { id: 'open-panel' };

   const controller = TransportationStationOpenController.createTransportationStationOpenController({
      showButtonEl,
      panelEl,
      cancelButtonEl,
      submitButtonEl,
      statusEl: {},
      transportationEl,
      transportationStationEl,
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
      { el: transportationStationEl, items: [MAIN_STATION] },
   ]);

   transportationStationEl.value = MAIN_STATION;
   await submitButtonEl.listeners.click();
   assert.deepEqual(payloads, [{
      transportation: TRANSPORTATION_NAME,
      transportationStation: MAIN_STATION,
   }]);
   assert.ok(
      statuses.some((entry) => (
         entry[1] === Strings.status.open(MAIN_STATION)
         && entry[2] === 'is-success'
      ))
   );
   assert.equal(transportationEl.value, '');
   assert.equal(transportationStationEl.value, '');
});


test('Test_CreateTransportationStationOpenController_TestValidationAndErrors_ExpectErrorStatuses', async () => {
   const statuses = [];
   const hides = [];
   const originalStatus = ConsoleStatusPresenter.setStatus;
   const originalLoadClosedStations = ConsoleOptionsLoader.loadClosedTransportationStations;
   const originalPopStations = ConsoleDropdownPopulator.populateTransportationStationDropdown;
   const originalHide = ControllerHelper.hideConsolePanel;
   const originalSetOpen = ConsoleOperationsClient.setTransportationStationOpen;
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
      ConsoleOptionsLoader.loadClosedTransportationStations = originalLoadClosedStations;
      ConsoleDropdownPopulator.populateTransportationStationDropdown = originalPopStations;
      ControllerHelper.hideConsolePanel = originalHide;
      ConsoleOperationsClient.setTransportationStationOpen = originalSetOpen;
      ApiErrorMessageResolver.resolveConsoleMutationError = originalResolve;
   });

   const cancelButtonEl = document.createElement('button');
   const submitButtonEl = document.createElement('button');
   const transportationEl = document.createElement('select');
   const transportationStationEl = document.createElement('select');

   const controller = TransportationStationOpenController.createTransportationStationOpenController({
      panelEl: {},
      cancelButtonEl,
      submitButtonEl,
      statusEl: {},
      transportationEl,
      transportationStationEl,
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
   ConsoleOptionsLoader.loadClosedTransportationStations = async () => {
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
   transportationStationEl.value = MAIN_STATION;
   ConsoleOperationsClient.setTransportationStationOpen = async () => ({ success: false });
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === MUTATION_FAILED && entry[2] === 'is-error'));

   statuses.length = 0;
   ConsoleOperationsClient.setTransportationStationOpen = async () => {
      throw new Error('network');
   };
   await submitButtonEl.listeners.click();
   assert.ok(statuses.some((entry) => entry[1] === Strings.common.requestFailed && entry[2] === 'is-error'));

   cancelButtonEl.listeners.click();
   assert.equal(hides.length, 1);

   const emptyController = TransportationStationOpenController.createTransportationStationOpenController();
   emptyController.hide();
   assert.equal(hides.length, 2);
});
