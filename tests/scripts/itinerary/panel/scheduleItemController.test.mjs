import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryEventTypes } from '../../../../scripts/itinerary/itineraryEventTypes.js';
import { ItineraryVisitDateResolver } from '../../../../scripts/itinerary/itineraryVisitDateResolver.js';
import { ScheduleItemConfirmationController } from '../../../../scripts/itinerary/panel/scheduleItemConfirmationController.js';
import { ScheduleItemController } from '../../../../scripts/itinerary/panel/scheduleItemController.js';
import { ScheduleItemSearcher } from '../../../../scripts/itinerary/panel/scheduleItemSearcher.js';
import { ScheduleItemTypes } from '../../../../scripts/itinerary/panel/scheduleItemTypes.js';
import { AnimalSelectorModel } from '../../../../scripts/itinerary/selectors/animalSelector/animalSelectorModel.js';
import { AttractionSelectorModel } from '../../../../scripts/itinerary/selectors/attractionSelector/attractionSelectorModel.js';
import { ScheduleItemKind } from '../../../../scripts/shared/enums/scheduleItemKind.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';


test('Test_BuildAnimalDraftEntry_TestMissingSpecies_ExpectNull', () => {
   const originals = {
      getAnimalSpecies: AnimalSelectorModel.getAnimalSpecies,
      getAnimalExhibit: AnimalSelectorModel.getAnimalExhibit,
      getAnimalStoredEnclosureName: AnimalSelectorModel.getAnimalStoredEnclosureName,
   };
   AnimalSelectorModel.getAnimalSpecies = () => '';
   AnimalSelectorModel.getAnimalExhibit = () => 'Africa Savanna';
   AnimalSelectorModel.getAnimalStoredEnclosureName = () => '';

   using cleanup = deferCleanup(() => {
      Object.assign(AnimalSelectorModel, originals);
   });

   const entry = ScheduleItemController.buildAnimalDraftEntry({});

   assert.equal(entry, null);
});


test('Test_BuildAnimalDraftEntry_TestSpeciesAndExhibit_ExpectEntry', () => {
   const originals = {
      getAnimalSpecies: AnimalSelectorModel.getAnimalSpecies,
      getAnimalExhibit: AnimalSelectorModel.getAnimalExhibit,
      getAnimalStoredEnclosureName: AnimalSelectorModel.getAnimalStoredEnclosureName,
   };
   const species = 'African Lion';
   const exhibit = 'Africa Savanna';
   AnimalSelectorModel.getAnimalSpecies = () => species;
   AnimalSelectorModel.getAnimalExhibit = () => exhibit;
   AnimalSelectorModel.getAnimalStoredEnclosureName = () => '';

   using cleanup = deferCleanup(() => {
      Object.assign(AnimalSelectorModel, originals);
   });

   const entry = ScheduleItemController.buildAnimalDraftEntry({});

   assert.deepEqual(entry, { species, exhibit });
});


test('Test_BuildAnimalDraftEntry_TestEnclosure_ExpectEnclosureName', () => {
   const originals = {
      getAnimalSpecies: AnimalSelectorModel.getAnimalSpecies,
      getAnimalExhibit: AnimalSelectorModel.getAnimalExhibit,
      getAnimalStoredEnclosureName: AnimalSelectorModel.getAnimalStoredEnclosureName,
   };
   const species = 'African Lion';
   const exhibit = 'Africa Savanna';
   const enclosureName = 'Yard A';
   AnimalSelectorModel.getAnimalSpecies = () => species;
   AnimalSelectorModel.getAnimalExhibit = () => exhibit;
   AnimalSelectorModel.getAnimalStoredEnclosureName = () => enclosureName;

   using cleanup = deferCleanup(() => {
      Object.assign(AnimalSelectorModel, originals);
   });

   const entry = ScheduleItemController.buildAnimalDraftEntry({});

   assert.deepEqual(entry, { species, exhibit, enclosure_name: enclosureName });
});


test('Test_BuildAttractionDraftEntry_TestBlankName_ExpectNull', () => {
   const original = AttractionSelectorModel.getAttractionName;
   AttractionSelectorModel.getAttractionName = () => '';

   using cleanup = deferCleanup(() => {
      AttractionSelectorModel.getAttractionName = original;
   });

   const entry = ScheduleItemController.buildAttractionDraftEntry({});

   assert.equal(entry, null);
});


test('Test_BuildAttractionDraftEntry_TestName_ExpectName', () => {
   const original = AttractionSelectorModel.getAttractionName;
   const name = 'Conservation Carousel';
   AttractionSelectorModel.getAttractionName = () => name;

   using cleanup = deferCleanup(() => {
      AttractionSelectorModel.getAttractionName = original;
   });

   const entry = ScheduleItemController.buildAttractionDraftEntry({});

   assert.equal(entry, name);
});


test('Test_BuildScheduleItemRequest_TestEventType_ExpectPayload', () => {
   const originals = {
      isScheduleItemEventType: ItineraryEventTypes.isScheduleItemEventType,
   };
   const itemType = 'arrival';
   const startTime = '10:00';
   const durationMinutes = 30;
   ItineraryEventTypes.isScheduleItemEventType = () => true;

   using cleanup = deferCleanup(() => {
      ItineraryEventTypes.isScheduleItemEventType = originals.isScheduleItemEventType;
   });

   const request = ScheduleItemController.buildScheduleItemRequest(itemType, null, [itemType], {
      startTime,
      durationMinutes,
   });

   assert.deepEqual(request, {
      itemType,
      key: '',
      startTime,
      durationMinutes,
   });
});


test('Test_BuildScheduleItemRequest_TestSearchDisabled_ExpectNull', () => {
   const originals = {
      isScheduleItemEventType: ItineraryEventTypes.isScheduleItemEventType,
      isScheduleItemSearchEnabled: ScheduleItemTypes.isScheduleItemSearchEnabled,
   };
   ItineraryEventTypes.isScheduleItemEventType = () => false;
   ScheduleItemTypes.isScheduleItemSearchEnabled = () => false;

   using cleanup = deferCleanup(() => {
      ItineraryEventTypes.isScheduleItemEventType = originals.isScheduleItemEventType;
      ScheduleItemTypes.isScheduleItemSearchEnabled = originals.isScheduleItemSearchEnabled;
   });

   const request = ScheduleItemController.buildScheduleItemRequest(
      ScheduleItemKind.ANIMAL.itemType,
      null,
      []
   );

   assert.equal(request, null);
});


test('Test_BuildScheduleItemRequest_TestMissingRow_ExpectNull', () => {
   const originals = {
      isScheduleItemEventType: ItineraryEventTypes.isScheduleItemEventType,
      isScheduleItemSearchEnabled: ScheduleItemTypes.isScheduleItemSearchEnabled,
   };
   ItineraryEventTypes.isScheduleItemEventType = () => false;
   ScheduleItemTypes.isScheduleItemSearchEnabled = () => true;

   using cleanup = deferCleanup(() => {
      ItineraryEventTypes.isScheduleItemEventType = originals.isScheduleItemEventType;
      ScheduleItemTypes.isScheduleItemSearchEnabled = originals.isScheduleItemSearchEnabled;
   });

   const request = ScheduleItemController.buildScheduleItemRequest(
      ScheduleItemKind.ANIMAL.itemType,
      null,
      []
   );

   assert.equal(request, null);
});


test('Test_BuildScheduleItemRequest_TestSelectedRow_ExpectPayload', () => {
   const originals = {
      isScheduleItemEventType: ItineraryEventTypes.isScheduleItemEventType,
      isScheduleItemSearchEnabled: ScheduleItemTypes.isScheduleItemSearchEnabled,
      getScheduleItemRowKind: ScheduleItemSearcher.getScheduleItemRowKind,
      getScheduleItemRowId: ScheduleItemSearcher.getScheduleItemRowId,
   };
   const itemType = ScheduleItemKind.ANIMAL.kind;
   const key = 'lion||savanna';
   ItineraryEventTypes.isScheduleItemEventType = () => false;
   ScheduleItemTypes.isScheduleItemSearchEnabled = () => true;
   ScheduleItemSearcher.getScheduleItemRowKind = () => itemType;
   ScheduleItemSearcher.getScheduleItemRowId = () => key;

   using cleanup = deferCleanup(() => {
      ItineraryEventTypes.isScheduleItemEventType = originals.isScheduleItemEventType;
      ScheduleItemTypes.isScheduleItemSearchEnabled = originals.isScheduleItemSearchEnabled;
      ScheduleItemSearcher.getScheduleItemRowKind = originals.getScheduleItemRowKind;
      ScheduleItemSearcher.getScheduleItemRowId = originals.getScheduleItemRowId;
   });

   const request = ScheduleItemController.buildScheduleItemRequest(
      ScheduleItemKind.ANIMAL.itemType,
      { id: 1 },
      [],
      {}
   );

   assert.deepEqual(request, { itemType, key });
});


test('Test_ScheduleSelectedItineraryItem_TestMissingRequest_ExpectFailed', async () => {
   const originals = {
      resolveEffectiveScheduleItemSelection: ScheduleItemSearcher.resolveEffectiveScheduleItemSelection,
      buildScheduleItemRequest: ScheduleItemController.buildScheduleItemRequest,
      createScheduleItemSaveFailedResult: ScheduleItemConfirmationController.createScheduleItemSaveFailedResult,
   };
   const failed = { ok: false };
   ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = () => ScheduleItemKind.ANIMAL.itemType;
   ScheduleItemController.buildScheduleItemRequest = () => null;
   ScheduleItemConfirmationController.createScheduleItemSaveFailedResult = () => failed;

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = originals.resolveEffectiveScheduleItemSelection;
      ScheduleItemController.buildScheduleItemRequest = originals.buildScheduleItemRequest;
      ScheduleItemConfirmationController.createScheduleItemSaveFailedResult = originals.createScheduleItemSaveFailedResult;
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      {},
      ScheduleItemKind.ANIMAL.itemType,
      null,
      []
   );

   assert.equal(result, failed);
});


test('Test_ScheduleSelectedItineraryItem_TestMissingDate_ExpectFailed', async () => {
   const originals = {
      resolveEffectiveScheduleItemSelection: ScheduleItemSearcher.resolveEffectiveScheduleItemSelection,
      buildScheduleItemRequest: ScheduleItemController.buildScheduleItemRequest,
      createScheduleItemSaveFailedResult: ScheduleItemConfirmationController.createScheduleItemSaveFailedResult,
      ensureItineraryVisitDate: ItineraryVisitDateResolver.ensureItineraryVisitDate,
   };
   const failed = { ok: false };
   const request = { itemType: ScheduleItemKind.ANIMAL.kind, key: 'a' };
   ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = () => ScheduleItemKind.ANIMAL.itemType;
   ScheduleItemController.buildScheduleItemRequest = () => request;
   ScheduleItemConfirmationController.createScheduleItemSaveFailedResult = () => failed;
   ItineraryVisitDateResolver.ensureItineraryVisitDate = async () => {
      throw new Error('no date');
   };

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = originals.resolveEffectiveScheduleItemSelection;
      ScheduleItemController.buildScheduleItemRequest = originals.buildScheduleItemRequest;
      ScheduleItemConfirmationController.createScheduleItemSaveFailedResult = originals.createScheduleItemSaveFailedResult;
      ItineraryVisitDateResolver.ensureItineraryVisitDate = originals.ensureItineraryVisitDate;
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      {},
      ScheduleItemKind.ANIMAL.itemType,
      {},
      []
   );

   assert.equal(result, failed);
});


test('Test_ScheduleSelectedItineraryItem_TestSuccess_ExpectScheduled', async () => {
   const originals = {
      resolveEffectiveScheduleItemSelection: ScheduleItemSearcher.resolveEffectiveScheduleItemSelection,
      buildScheduleItemRequest: ScheduleItemController.buildScheduleItemRequest,
      ensureItineraryVisitDate: ItineraryVisitDateResolver.ensureItineraryVisitDate,
      scheduleItineraryItemWithConfirmation: ScheduleItemConfirmationController.scheduleItineraryItemWithConfirmation,
   };
   const request = { itemType: ScheduleItemKind.ANIMAL.kind, key: 'a' };
   ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = () => ScheduleItemKind.ANIMAL.itemType;
   ScheduleItemController.buildScheduleItemRequest = () => request;
   ItineraryVisitDateResolver.ensureItineraryVisitDate = async () => {};
   ScheduleItemConfirmationController.scheduleItineraryItemWithConfirmation = async (nextRequest) => ({
      ok: true,
      request: nextRequest,
   });

   using cleanup = deferCleanup(() => {
      ScheduleItemSearcher.resolveEffectiveScheduleItemSelection = originals.resolveEffectiveScheduleItemSelection;
      ScheduleItemController.buildScheduleItemRequest = originals.buildScheduleItemRequest;
      ItineraryVisitDateResolver.ensureItineraryVisitDate = originals.ensureItineraryVisitDate;
      ScheduleItemConfirmationController.scheduleItineraryItemWithConfirmation = originals.scheduleItineraryItemWithConfirmation;
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      {},
      ScheduleItemKind.ANIMAL.itemType,
      {},
      [],
      { startTime: '11:00' }
   );

   assert.deepEqual(result, { ok: true, request });
});
