import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { AttractionSelector } from '../../../../scripts/itinerary/selectors/attractionSelector.js';
import { AttractionSelectorModel } from '../../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { AttractionSelectorRenderer } from '../../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorRenderer.js';
import { AttractionSelectorPrompter } from '../../../../scripts/itinerary/selectors/attractionSelectorPrompter.js';
import { SelectorControllerFactory } from '../../../../scripts/itinerary/selectors/selectorControllerFactory.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_CreateItineraryAttractionSelectorController_TestWiring_ExpectFactoryConfig', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalLink = AttractionSelectorModel.getAttractionInfoLink;
   let captured;
   const controllerResult = { ok: true };
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return controllerResult;
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      AttractionSelectorModel.getAttractionInfoLink = originalLink;
   });

   const controller = AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });

   assert.deepEqual(controller, controllerResult);
   assert.equal(captured.storageKey, AttractionSelector.STORAGE_KEY);
   const query = 'ride';
   assert.deepEqual(captured.buildSearchPayload(query), {
      query,
      includeAttractions: true,
      includeClosedAttractions: false,
   });
   const attractions = ['a'];
   assert.equal(
      captured.extractRows({ attractions }).at(Position.FIRST),
      attractions.at(Position.FIRST)
   );
});


test('Test_GetTitleHref_TestInfoLink_ExpectAttractionInfoLinkGetter', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return { ok: true };
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
   });

   AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });

   assert.equal(captured.getTitleHref, AttractionSelectorModel.getAttractionInfoLink);
   assert.equal(captured.onTitleClick, undefined);
});


test('Test_OnBeforeToggleAdd_TestNoConfirm_ExpectProceed', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalClosed = AttractionSelectorModel.shouldConfirmClosedAttraction;
   const originalAlso = AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction;
   let captured;
   const proceeds = [];
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return { ok: true };
   };
   AttractionSelectorModel.shouldConfirmClosedAttraction = () => false;
   AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = () => false;

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      AttractionSelectorModel.shouldConfirmClosedAttraction = originalClosed;
      AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = originalAlso;
   });

   AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });
   captured.onBeforeToggleAdd({
      row: { name: 'Carousel' },
      isSelected: false,
      proceed: () => proceeds.push('direct'),
   });

   assert.deepEqual(proceeds, ['direct']);
});


test('Test_OnBeforeToggleAdd_TestAlsoTransportation_ExpectPrompt', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalClosed = AttractionSelectorModel.shouldConfirmClosedAttraction;
   const originalAlso = AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction;
   const originalPromptAlso = AttractionSelectorPrompter.promptForAlsoTransportationAttractionSelection;
   let captured;
   const proceeds = [];
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return { ok: true };
   };
   AttractionSelectorModel.shouldConfirmClosedAttraction = () => false;
   AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = () => true;
   AttractionSelectorPrompter.promptForAlsoTransportationAttractionSelection = (_row, proceed) => {
      proceed();
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      AttractionSelectorModel.shouldConfirmClosedAttraction = originalClosed;
      AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = originalAlso;
      AttractionSelectorPrompter.promptForAlsoTransportationAttractionSelection = originalPromptAlso;
   });

   AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });
   captured.onBeforeToggleAdd({
      row: { name: TestPlaces.transportation.ZOOMMOBILE },
      isSelected: false,
      proceed: () => proceeds.push('also'),
   });

   assert.ok(proceeds.includes('also'));
});


test('Test_OnBeforeToggleAdd_TestClosed_ExpectPrompt', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalClosed = AttractionSelectorModel.shouldConfirmClosedAttraction;
   const originalAlso = AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction;
   const originalPromptClosed = AttractionSelectorPrompter.promptForClosedAttractionSelection;
   let captured;
   const proceeds = [];
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return { ok: true };
   };
   AttractionSelectorModel.shouldConfirmClosedAttraction = () => true;
   AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = () => false;
   AttractionSelectorPrompter.promptForClosedAttractionSelection = (_row, continueAdd) => {
      continueAdd();
   };

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      AttractionSelectorModel.shouldConfirmClosedAttraction = originalClosed;
      AttractionSelectorModel.shouldConfirmAlsoTransportationAttraction = originalAlso;
      AttractionSelectorPrompter.promptForClosedAttractionSelection = originalPromptClosed;
   });

   AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });
   captured.onBeforeToggleAdd({
      row: { name: 'Closed' },
      isSelected: false,
      proceed: () => proceeds.push('closed'),
   });

   assert.ok(proceeds.includes('closed'));
});


test('Test_RenderExtraControls_TestIncludeClosed_ExpectSearchPayload', () => {
   const originalCreate = SelectorControllerFactory.createItinerarySelectorController;
   const originalToggle = AttractionSelectorRenderer.renderIncludeClosedAttractionsToggle;
   let captured;
   SelectorControllerFactory.createItinerarySelectorController = (options) => {
      captured = options;
      return { ok: true };
   };
   AttractionSelectorRenderer.renderIncludeClosedAttractionsToggle = ({ onChange }) => {
      onChange(true);
   };
   const query = 'ride';

   using cleanup = deferCleanup(() => {
      SelectorControllerFactory.createItinerarySelectorController = originalCreate;
      AttractionSelectorRenderer.renderIncludeClosedAttractionsToggle = originalToggle;
   });

   AttractionSelector.createItineraryAttractionSelectorController({
      mountEl: document.createElement('div'),
   });
   captured.renderExtraControls({
      bodyEl: document.createElement('div'),
      rerunSearch: () => {},
   });

   assert.deepEqual(captured.buildSearchPayload(query), {
      query,
      includeAttractions: true,
      includeClosedAttractions: true,
   });
});
