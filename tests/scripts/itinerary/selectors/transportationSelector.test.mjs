import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { ItinerarySearchContext } from '../../../../scripts/itinerary/itinerarySearchContext.js';
import { SelectorControllerFactory } from '../../../../scripts/itinerary/selectors/selectorControllerFactory.js';
import { TransportationSelector } from '../../../../scripts/itinerary/selectors/transportationSelector.js';
import { TransportationSelectorModel } from '../../../../scripts/itinerary/selectors/transportationSelector/transportationSelectorModel.js';
import { TransportationSelectorPrompter } from '../../../../scripts/itinerary/selectors/transportationSelectorPrompter.js';
import { StorageKeys } from '../../../../scripts/itinerary/storageKeys.js';
import { Strings } from '../../../../scripts/strings.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

installDomTestHooks();


test('Test_CreateItineraryTransportationSelectorController_TestWiring_ExpectFactoryOptions', () => {
   const original = SelectorControllerFactory.createItinerarySelectorController;
   let captured;
   const controllerResult = { controller: true };
   const mountEl = { id: 'mount' };
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return controllerResult;
   };
   const zoomobile = { name: TestPlaces.transportation.ZOOMMOBILE };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = original;
   });

   const controller = TransportationSelector.createItineraryTransportationSelectorController({
      mountEl,
   });

   assert.deepEqual(controller, controllerResult);
   assert.equal(TransportationSelector.STORAGE_KEY, StorageKeys.TRANSPORTATIONS_KEY);
   assert.equal(captured.storageKey, TransportationSelector.STORAGE_KEY);
   assert.equal(captured.hideNextButton, true);
   assert.equal(captured.migrateSelected, TransportationSelectorModel.migrateStoredTransportations);
   assert.equal(captured.getId, TransportationSelectorModel.getTransportationId);
   assert.equal(captured.h1, Strings.itinerary.selectors.titleTransportations);
   assert.deepEqual(captured.extractRows({ transportations: [zoomobile] }), [zoomobile]);
   assert.deepEqual(captured.extractRows({}), []);
   const query = 'bus';
   assert.deepEqual(captured.buildSearchPayload(query), {
      query,
      includeTransportations: true,
   });
   assert.equal(captured.getInfoLink(), null);
});


test('Test_GetTitleHref_TestTransportation_ExpectInfoLinkGetter', () => {
   const originalFactory = SelectorControllerFactory.createItinerarySelectorController;
   const originalLink = TransportationSelectorModel.getTransportationInfoLink;
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };
   TransportationSelectorModel.getTransportationInfoLink = (row) => row.link || null;
   const href = '/info';

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalFactory;
      TransportationSelectorModel.getTransportationInfoLink = originalLink;
   });

   TransportationSelector.createItineraryTransportationSelectorController();

   assert.equal(captured.getTitleHref, TransportationSelectorModel.getTransportationInfoLink);
   assert.equal(captured.getTitleHref({ link: href }), href);
   assert.equal(captured.getTitleHref({}), null);
});


test('Test_GetTitleHref_TestTransportation_ExpectNoTitleClick', () => {
   const originalFactory = SelectorControllerFactory.createItinerarySelectorController;
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalFactory;
   });

   TransportationSelector.createItineraryTransportationSelectorController();

   assert.equal(captured.onTitleClick, undefined);
   assert.equal(captured.shouldEnableTitleClick, undefined);
});


test('Test_OnBeforeToggleAdd_TestAlreadySelected_ExpectProceed', () => {
   const originalFactory = SelectorControllerFactory.createItinerarySelectorController;
   const originalShouldConfirm = TransportationSelectorModel.shouldConfirmAddAsTransportation;
   const originalPrompt = TransportationSelectorPrompter.promptForAddAsTransportationSelection;
   const prompts = [];
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };
   TransportationSelectorModel.shouldConfirmAddAsTransportation = ({ isSelected }) => !isSelected;
   TransportationSelectorPrompter.promptForAddAsTransportationSelection = (...args) => {
      prompts.push(args);
   };
   let proceeded = 0;

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalFactory;
      TransportationSelectorModel.shouldConfirmAddAsTransportation = originalShouldConfirm;
      TransportationSelectorPrompter.promptForAddAsTransportationSelection = originalPrompt;
   });

   TransportationSelector.createItineraryTransportationSelectorController();
   captured.onBeforeToggleAdd({
      row: { name: TestPlaces.transportation.ZOOMMOBILE },
      isSelected: true,
      proceed: () => { proceeded += 1; },
   });

   assert.equal(proceeded, 1);
   assert.equal(prompts.length, 0);
});


test('Test_OnBeforeToggleAdd_TestAdding_ExpectPrompt', () => {
   const originalFactory = SelectorControllerFactory.createItinerarySelectorController;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalShouldConfirm = TransportationSelectorModel.shouldConfirmAddAsTransportation;
   const originalPrompt = TransportationSelectorPrompter.promptForAddAsTransportationSelection;
   const prompts = [];
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return {};
   };
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ date: VisitDateValidator.isoDateString(2026, 6, 15) });
   TransportationSelectorModel.shouldConfirmAddAsTransportation = ({ isSelected }) => !isSelected;
   TransportationSelectorPrompter.promptForAddAsTransportationSelection = (...args) => {
      prompts.push(args);
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalFactory;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      TransportationSelectorModel.shouldConfirmAddAsTransportation = originalShouldConfirm;
      TransportationSelectorPrompter.promptForAddAsTransportationSelection = originalPrompt;
   });

   TransportationSelector.createItineraryTransportationSelectorController();
   captured.onBeforeToggleAdd({
      row: { name: TestPlaces.transportation.ZOOMMOBILE },
      isSelected: false,
      proceed: () => {},
   });

   assert.equal(prompts.length, 1);
   assert.equal(typeof captured.getContext, 'function');
});
