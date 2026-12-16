import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ScheduleItemModuleView } from '../../../../../scripts/itinerary/panel/components/scheduleItemModuleView.js';
import { ScheduleItemModuleFormBuilder } from '../../../../../scripts/itinerary/panel/components/scheduleItemModuleFormBuilder.js';
import { ScheduleItemTimeFields } from '../../../../../scripts/itinerary/panel/components/scheduleItemTimeFields.js';
import { ScheduleItemTypes } from '../../../../../scripts/itinerary/panel/scheduleItemTypes.js';
import { ResultRenderer } from '../../../../../scripts/itinerary/selectors/base/resultRenderer.js';
import { AnimalSelectorModel } from '../../../../../scripts/itinerary/selectors/animalSelector/animalSelectorModel.js';
import { AttractionSelectorModel } from '../../../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { GuardiansTalkSelectorModel } from '../../../../../scripts/itinerary/selectors/guardiansTalkSelector/guardiansTalkSelectorModel.js';
import { TransportationSelectorModel } from '../../../../../scripts/itinerary/selectors/transportationSelector/transportationSelectorModel.js';
import { WildEncounterSelectorModel } from '../../../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterSelectorModel.js';
import { ScheduleItemKind } from '../../../../../scripts/shared/enums/scheduleItemKind.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

function _stubRowRenderer() {
   const configs = [];
   const originalCreate = ResultRenderer.createDefaultSelectorRowLeftRenderer;

   ResultRenderer.createDefaultSelectorRowLeftRenderer = (config) => {
      configs.push(config);
      return () => config;
   };

   return { configs, originalCreate };
}

installDomTestHooks();


test('Test_BuildSearchRowRenderer_TestAnimal_ExpectAnimalTitle', () => {
   const { originalCreate } = _stubRowRenderer();

   using cleanup = deferCleanup(() => {
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   const renderer = ScheduleItemModuleView.buildSearchRowRenderer(
      ScheduleItemKind.ANIMAL.itemType
   );

   assert.equal(renderer().getTitle, AnimalSelectorModel.getAnimalTitleLine);
});


test('Test_BuildSearchRowRenderer_TestGuardiansTalk_ExpectTalkTitle', () => {
   const { originalCreate } = _stubRowRenderer();

   using cleanup = deferCleanup(() => {
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   const renderer = ScheduleItemModuleView.buildSearchRowRenderer(
      ScheduleItemKind.GUARDIANS_TALK.itemType
   );

   assert.equal(renderer().getTitle, GuardiansTalkSelectorModel.getGuardiansTalkDisplayName);
});


test('Test_BuildSearchRowRenderer_TestWildEncounter_ExpectEncounterTitle', () => {
   const { originalCreate } = _stubRowRenderer();

   using cleanup = deferCleanup(() => {
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   const renderer = ScheduleItemModuleView.buildSearchRowRenderer(
      ScheduleItemKind.WILD_ENCOUNTER.itemType
   );

   assert.equal(renderer().getTitle, WildEncounterSelectorModel.getWildEncounterName);
});


test('Test_BuildSearchRowRenderer_TestTransportation_ExpectRideTitle', () => {
   const { originalCreate } = _stubRowRenderer();

   using cleanup = deferCleanup(() => {
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   const renderer = ScheduleItemModuleView.buildSearchRowRenderer(
      ScheduleItemKind.TRANSPORTATION.itemType
   );

   assert.equal(renderer().getTitle, TransportationSelectorModel.getTransportationName);
});


test('Test_BuildSearchRowRenderer_TestAttraction_ExpectAttractionTitle', () => {
   const { originalCreate } = _stubRowRenderer();

   using cleanup = deferCleanup(() => {
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   const renderer = ScheduleItemModuleView.buildSearchRowRenderer(
      ScheduleItemKind.ATTRACTION.itemType
   );

   assert.equal(renderer().getTitle, AttractionSelectorModel.getAttractionTitle);
});


test('Test_BuildSearchRowRenderer_TestAnimalParts_ExpectSpeciesAndEnclosure', () => {
   const { configs, originalCreate } = _stubRowRenderer();
   const species = TestPlaces.animals.AMUR_TIGER;
   const enclosureName = TestPlaces.enclosures.INDOOR;
   const originalSpecies = AnimalSelectorModel.getAnimalSpecies;
   const originalEnclosure = AnimalSelectorModel.getAnimalEnclosureName;

   AnimalSelectorModel.getAnimalSpecies = () => species;
   AnimalSelectorModel.getAnimalEnclosureName = () => enclosureName;

   using cleanup = deferCleanup(() => {
      AnimalSelectorModel.getAnimalSpecies = originalSpecies;
      AnimalSelectorModel.getAnimalEnclosureName = originalEnclosure;
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   ScheduleItemModuleView.buildSearchRowRenderer(ScheduleItemKind.ANIMAL.itemType);
   const animalConfig = configs.find(
      (config) => config.getTitle === AnimalSelectorModel.getAnimalTitleLine
   );
   const titleParts = animalConfig.getTitleParts({});

   assert.deepEqual(titleParts, { species, enclosureName });
});


test('Test_BuildSearchRowRenderer_TestTransportationLink_ExpectTitleHref', () => {
   const { configs, originalCreate } = _stubRowRenderer();
   const infoLink = 'https://example.com/ride';
   const originalLink = TransportationSelectorModel.getTransportationInfoLink;

   TransportationSelectorModel.getTransportationInfoLink = () => infoLink;

   using cleanup = deferCleanup(() => {
      TransportationSelectorModel.getTransportationInfoLink = originalLink;
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   ScheduleItemModuleView.buildSearchRowRenderer(ScheduleItemKind.TRANSPORTATION.itemType);
   const transportationConfig = configs.find(
      (config) => config.getTitle === TransportationSelectorModel.getTransportationName
   );
   assert.equal(transportationConfig.getTitleHref, TransportationSelectorModel.getTransportationInfoLink);
   assert.equal(transportationConfig.getTitleHref({}), infoLink);
});


test('Test_BuildSearchRowRenderer_TestTransportationMissingLink_ExpectNullTitleHref', () => {
   const { configs, originalCreate } = _stubRowRenderer();
   const originalLink = TransportationSelectorModel.getTransportationInfoLink;

   TransportationSelectorModel.getTransportationInfoLink = () => null;

   using cleanup = deferCleanup(() => {
      TransportationSelectorModel.getTransportationInfoLink = originalLink;
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   ScheduleItemModuleView.buildSearchRowRenderer(ScheduleItemKind.TRANSPORTATION.itemType);
   const transportationConfig = configs.find(
      (config) => config.getTitle === TransportationSelectorModel.getTransportationName
   );
   assert.equal(transportationConfig.getTitleHref({}), null);
});


test('Test_BuildSearchRowRenderer_TestAttractionLink_ExpectTitleHref', () => {
   const { configs, originalCreate } = _stubRowRenderer();
   const infoLink = 'https://example.com/ride-attraction';
   const originalLink = AttractionSelectorModel.getAttractionInfoLink;

   AttractionSelectorModel.getAttractionInfoLink = () => infoLink;

   using cleanup = deferCleanup(() => {
      AttractionSelectorModel.getAttractionInfoLink = originalLink;
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   ScheduleItemModuleView.buildSearchRowRenderer(ScheduleItemKind.ATTRACTION.itemType);
   const attractionConfig = configs.find(
      (config) => config.getTitle === AttractionSelectorModel.getAttractionTitle
   );
   assert.equal(attractionConfig.getTitleHref, AttractionSelectorModel.getAttractionInfoLink);
   assert.equal(attractionConfig.getTitleHref({}), infoLink);
});


test('Test_BuildSearchRowRenderer_TestAttractionMissingLink_ExpectNullTitleHref', () => {
   const { configs, originalCreate } = _stubRowRenderer();
   const originalLink = AttractionSelectorModel.getAttractionInfoLink;

   AttractionSelectorModel.getAttractionInfoLink = () => null;

   using cleanup = deferCleanup(() => {
      AttractionSelectorModel.getAttractionInfoLink = originalLink;
      ResultRenderer.createDefaultSelectorRowLeftRenderer = originalCreate;
   });

   ScheduleItemModuleView.buildSearchRowRenderer(ScheduleItemKind.ATTRACTION.itemType);
   const attractionConfig = configs.find(
      (config) => config.getTitle === AttractionSelectorModel.getAttractionTitle
   );
   assert.equal(attractionConfig.getTitleHref({}), null);
});


test('Test_BuildScheduleItemModuleBody_TestStrings_ExpectFields', () => {
   const originalSelect = ScheduleItemModuleFormBuilder.createSelectField;
   const originalLabel = ScheduleItemModuleFormBuilder.createFieldLabel;
   const originalCheckbox = ScheduleItemModuleFormBuilder.createOnlyItineraryItemsCheckbox;
   const originalTypes = ScheduleItemTypes.buildScheduleItemTypeOptions;
   const originalTimes = ScheduleItemTimeFields.makeScheduleItemTimeFields;
   const searchPlaceholder = 'Find…';
   const searchLabel = 'Search';
   const labelCalls = [];

   ScheduleItemModuleFormBuilder.createSelectField = () => ({
      field: document.createElement('div'),
      select: document.createElement('select'),
   });
   ScheduleItemModuleFormBuilder.createFieldLabel = (text, inputId) => {
      labelCalls.push({ text, inputId });
      return document.createElement('label');
   };
   ScheduleItemModuleFormBuilder.createOnlyItineraryItemsCheckbox = () => ({
      wrap: document.createElement('div'),
      checkbox: document.createElement('input'),
   });
   ScheduleItemTypes.buildScheduleItemTypeOptions = () => [{ value: 'animals', label: 'Animals' }];
   ScheduleItemTimeFields.makeScheduleItemTimeFields = () => ({
      fields: [document.createElement('div')],
   });

   using cleanup = deferCleanup(() => {
      ScheduleItemModuleFormBuilder.createSelectField = originalSelect;
      ScheduleItemModuleFormBuilder.createFieldLabel = originalLabel;
      ScheduleItemModuleFormBuilder.createOnlyItineraryItemsCheckbox = originalCheckbox;
      ScheduleItemTypes.buildScheduleItemTypeOptions = originalTypes;
      ScheduleItemTimeFields.makeScheduleItemTimeFields = originalTimes;
   });

   const bodyParts = ScheduleItemModuleView.buildScheduleItemModuleBody({
      typeLabel: 'Type',
      searchLabel,
      searchPlaceholder,
      onlyItineraryItemsLabel: 'Only itinerary',
   }, ['lunch']);

   assert.ok(bodyParts.body.classList.contains('schedule-item-module-body'));
   assert.equal(bodyParts.typeSelect.tagName.toLowerCase(), 'select');
   assert.equal(bodyParts.searchInput.id, ScheduleItemModuleView.SEARCH_INPUT_ID);
   assert.equal(bodyParts.searchInput.className, 'schedule-item-search-input');
   assert.equal(bodyParts.searchInput.placeholder, searchPlaceholder);
   assert.deepEqual(labelCalls, [{
      text: searchLabel,
      inputId: ScheduleItemModuleView.SEARCH_INPUT_ID,
   }]);
   assert.ok(bodyParts.resultsEl.classList.contains('schedule-item-results'));
   const resultsStatusEl = bodyParts.body.querySelector('.results-status');

   assert.equal(bodyParts.resultsEl.hasAttribute('aria-live'), false);
   assert.equal(resultsStatusEl.getAttribute('role'), 'status');
   assert.equal(resultsStatusEl.classList.contains('sr-only'), true);
   assert.equal(bodyParts.body.children.indexOf(resultsStatusEl), bodyParts.body.children.indexOf(bodyParts.resultsEl) + 1);
   assert.ok(bodyParts.scheduleTimeFields);
});
