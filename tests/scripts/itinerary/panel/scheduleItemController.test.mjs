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
import {
   ItineraryItemFormatter,
} from '../../../../scripts/itinerary/panel/itineraryItemFormatter.js';
import { ItineraryErrorType } from '../../../../scripts/shared/enums/itineraryErrorType.js';
import {
   ItinerarySaveIssueItemType,
} from '../../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { Position } from '../../../../scripts/shared/enums/position.js';
import { Strings } from '../../../../scripts/strings.js';
import {
   MOCK_ERROR_TYPES,
   mockJsonResponse,
   mockScheduleItemFetch,
   installScheduleItemActionsTestHooks,
} from '../../helpers/scheduleItemActionsTestSetup.mjs';
import { ItineraryErrorTypes } from '../../../../scripts/itinerary/itineraryErrorTypes.js';
import {
   ScheduleItemKeySeparator,
} from '../../../../scripts/itinerary/scheduleItemKeySeparator.js';
import {
   TransportationScheduleItemKey,
} from '../../../../scripts/itinerary/selectors/transportationSelector/transportationScheduleItemKey.js';


const visitDate = '2026-06-15';
const species = 'Amur Tiger';
const exhibit = 'Eurasia Wilds';


function _mockItineraryDateResponse() {
   return mockJsonResponse({ date: visitDate });
}


installScheduleItemActionsTestHooks();


const animalRow = {
   species,
   exhibit,
   scheduleItemKind: ScheduleItemKind.ANIMAL.kind,
};


const animalItinerary = {
   date: visitDate,
   animals: [{ species, exhibit }],
   attractions: [],
};


const emptyItinerary = {
   date: visitDate,
   animals: [],
   attractions: [],
};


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


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemPersistsSuppressionBeforeConfirming_ExpectOk', async () => {
   const requests = [];

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      if (url === '/suppress-itinerary-warning') {
         return mockJsonResponse({
            status: ItineraryErrorType.SUCCESS,
            suppressed_warnings: [],
            itinerary_config: {
               itinerary_error_types: MOCK_ERROR_TYPES,
               suppressed_error_types: [ItineraryErrorType.ITEM_NOT_ON_ITINERARY],
            },
         });
      }

      const isConfirmed = Boolean(
         requests.filter((request) => request.url === '/schedule-itinerary-item').at(-1)
            ?.body?.confirmingScheduleItemNotOnItinerary
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.ITEM_NOT_ON_ITINERARY,
         reasons: [],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      { date: visitDate, animals: [], attractions: [] },
      ScheduleItemKind.ANIMAL.itemType,
      { species, exhibit, scheduleItemKind: ScheduleItemKind.ANIMAL.kind },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const label = document.querySelector('.tzg-popup-do-not-show-again');
   const confirmButton = document.querySelector('.tzg-popup-confirm');
   const checkbox = label?.children?.find((child) => child.tagName === 'input');

   assert.ok(checkbox);
   assert.ok(confirmButton);
   checkbox.checked = true;
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.deepEqual(
      requests.map((request) => request.url),
      [
         '/schedule-itinerary-item',
         '/suppress-itinerary-warning',
         '/schedule-itinerary-item',
      ]
   );
   assert.equal(requests[Position.SECOND].body.warningType, ItineraryErrorType.ITEM_NOT_ON_ITINERARY);
   assert.equal(requests[Position.THIRD].body.confirmingScheduleItemNotOnItinerary, true);
   assert.equal(
      requests[Position.THIRD].body.suppressScheduleItemNotOnItineraryWarning,
      undefined
   );
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemConfirmsBeforeSchedulingANewAnimal_ExpectOk', async () => {
   const requests = [];

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(-1)?.body?.confirmingScheduleItemNotOnItinerary
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.ITEM_NOT_ON_ITINERARY,
         reasons: isConfirmed ? [] : [],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      { date: visitDate, animals: [], attractions: [] },
      ScheduleItemKind.ANIMAL.itemType,
      { species, exhibit, scheduleItemKind: ScheduleItemKind.ANIMAL.kind },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const confirmButton = document.querySelector('.tzg-popup-confirm');

   assert.ok(confirmButton);
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingScheduleItemNotOnItinerary, false);
   assert.equal(requests[Position.SECOND].body.confirmingScheduleItemNotOnItinerary, true);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemConfirmsBeforeSchedulingATalkWithout_ExpectOk', async () => {
   const requests = [];
   const talkName = 'Komodo Dragon';
   const startTime = '2:00 PM';
   const location = 'Australasia Pavilion';

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(-1)?.body?.confirmingGuardiansTalkWithoutAnimal
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
         reasons: isConfirmed ? [] : [{
            code: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
            items: [{
               name: talkName,
               item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
               start_time: startTime,
               location,
            }],
         }],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: '2026-06-15',
         animals: [],
         attractions: [],
         guardiansTalks: [{ name: talkName }],
      },
      'guardians_talks',
      { name: talkName, scheduleItemKind: 'guardians_talks' },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const confirmButton = document.querySelector('.tzg-popup-confirm');
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.ok(confirmButton);
   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.guardiansTalkWithoutAnimalMessage(
         talkName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingGuardiansTalkWithoutAnimal, false);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkWithoutAnimal, true);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemConfirmsBeforeSchedulingAGuardiansTalk_ExpectOk', async () => {
   const requests = [];
   const talkName = 'African Lion';
   const startTime = '10:00';

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(-1)?.body?.confirmingGuardiansTalkUnschedule
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
         reasons: isConfirmed ? [] : [{
            code: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
            items: [{
               name: talkName,
               item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
               start_time: startTime,
            }],
         }],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: '2026-06-15',
         animals: [{ species, exhibit, start_time: startTime }],
         attractions: [],
         guardiansTalks: [{ name: talkName }],
      },
      'guardians_talks',
      { name: talkName, scheduleItemKind: 'guardians_talks' },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const confirmButton = document.querySelector('.tzg-popup-confirm');
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.ok(confirmButton);
   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.guardiansTalkRescheduleMessage(
         talkName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingGuardiansTalkUnschedule, false);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkUnschedule, true);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemReturnsCancelledWhenGuardiansTalkReschedule_ExpectOk', async () => {
   globalThis.fetch = mockScheduleItemFetch({
      routes: {
         '/schedule-itinerary-item': {
            status: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
            reasons: [{
               code: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
               items: [{
                  name: 'Arctic Wolf',
                  item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                  start_time: '11:00',
               }],
            }],
         },
      },
   });

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: '2026-06-15',
         animals: [{ species, exhibit, start_time: '11:00' }],
         attractions: [],
         guardiansTalks: [{ name: 'Arctic Wolf' }],
      },
      'guardians_talks',
      { name: 'Arctic Wolf', scheduleItemKind: 'guardians_talks' },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   document.querySelector('.tzg-popup-cancel')?.click();

   const result = await schedulePromise;

   assert.equal(result.cancelled, true);
   assert.equal(result.errorType, ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemConfirmsBeforeSchedulingAWildEncounter_ExpectOk', async () => {
   const requests = [];
   const encounterName = 'African Rainforest';
   const startTime = '14:00';

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(-1)?.body?.confirmingWildEncounterUnschedule
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
         reasons: isConfirmed ? [] : [{
            code: ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
            items: [{
               name: encounterName,
               item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
               start_time: startTime,
            }],
         }],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: '2026-06-15',
         animals: [{ species, exhibit, start_time: startTime }],
         attractions: [],
         wildEncounters: [{ name: encounterName }],
      },
      'wild_encounters',
      { name: encounterName, start_time: startTime, scheduleItemKind: 'wild_encounters' },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const confirmButton = document.querySelector('.tzg-popup-confirm');
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.ok(confirmButton);
   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.wildEncounterRescheduleMessage(
         encounterName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingWildEncounterUnschedule, false);
   assert.equal(requests[Position.SECOND].body.confirmingWildEncounterUnschedule, true);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemConfirmsMultipleBuildWarningsTogether_ExpectOk', async () => {
   const requests = [];

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const body = requests.at(-1)?.body ?? {};
      const isConfirmed = Boolean(
         body.confirmingGuardiansTalkUnschedule
         && body.confirmingGuardiansTalkWithoutAnimal
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
         reasons: isConfirmed ? [] : [
            {
               code: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
               items: [{
                  name: 'Amur Tiger',
                  item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                  start_time: '11:00 AM',
               }],
            },
            {
               code: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
               items: [{
                  name: 'Amur Tiger',
                  item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                  start_time: '11:00 AM',
               }],
            },
         ],
      });
   };

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: '2026-06-15',
         animals: [{ species: 'African Lion', exhibit: 'Africa Savanna', start_time: '11:00 AM' }],
         attractions: [],
         guardiansTalks: [],
      },
      'guardians_talks',
      {
         name: 'Amur Tiger',
         start_time: '11:00 AM',
         scheduleItemKind: 'guardians_talks',
      },
      []
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(
      document.querySelector('.itin-top-title')?.textContent,
      Strings.itinerary.confirmation.saveIssuesTitle
   );
   assert.equal(
      document.querySelectorAll('.itin-build-warning-module').length,
      Position.THIRD
   );

   document.querySelector('.tzg-popup-confirm')?.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkUnschedule, true);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkWithoutAnimal, true);
});


test('Test_ScheduleItemActions_TestScheduleItemActionsScheduleSelectedItineraryItemAdjustsAttractionOutsideOperatingHours_ExpectOk', async () => {
   const requests = [];

   globalThis.fetch = async (url, options = {}) => {
      if (url === '/get-itinerary-date') {
         return _mockItineraryDateResponse();
      }

      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(-1)?.body?.confirmingAttractionOutsideOperatingHours
      );

      return mockJsonResponse({
         status: isConfirmed ? ItineraryErrorType.SUCCESS : ItineraryErrorType.ATTRACTION_OUTSIDE_OPERATING_HOURS,
         reasons: [],
      });
   };

   const attractionName = 'Splash Island';
   const startTime = '10:00 AM';

   const schedulePromise = ScheduleItemController.scheduleSelectedItineraryItem(
      {
         date: visitDate,
         animals: [],
         attractions: [{ name: attractionName }],
      },
      ScheduleItemKind.ATTRACTION.itemType,
      {
         name: attractionName,
         scheduleItemKind: ScheduleItemKind.ATTRACTION.kind,
      },
      [],
      {
         startTime,
      }
   );

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const title = document.querySelector('.itin-top-title');
   const confirmButton = document.querySelector('.tzg-popup-confirm');
   const cancelButton = document.querySelector('.tzg-popup-cancel');

   assert.equal(title?.textContent, Strings.itinerary.confirmation.attractionOutsideOperatingHoursTitle);
   assert.equal(confirmButton?.textContent, Strings.itinerary.actions.adjust);
   assert.equal(cancelButton?.textContent, Strings.itinerary.actions.cancel);
   confirmButton.click();

   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   const result = await schedulePromise;

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingAttractionOutsideOperatingHours, false);
   assert.equal(requests[Position.SECOND].body.confirmingAttractionOutsideOperatingHours, true);
   assert.equal(requests[Position.SECOND].body.startTime, startTime);
});


test('Test_ResolveItineraryErrorMessage_TestNoAvailableSlot_ExpectMessage', () => {
   const errorType = ItineraryErrorType.NO_AVAILABLE_SLOT;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestRequestedTimeNotAvailable_ExpectMessage', () => {
   const errorType = ItineraryErrorType.REQUESTED_TIME_NOT_AVAILABLE;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestItemAlreadyScheduled_ExpectMessage', () => {
   const errorType = ItineraryErrorType.ITEM_ALREADY_SCHEDULED;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestBulkAlreadyScheduled_ExpectMessage', () => {
   const errorType = ItineraryErrorType.BULK_SCHEDULE_ITINERARY_ALREADY_SCHEDULED;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestUnscheduleAllNothingScheduled_ExpectMessage', () => {
   const errorType = ItineraryErrorType.UNSCHEDULE_ALL_NOTHING_SCHEDULED;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestActivityNotOnDaySchedule_ExpectMessage', () => {
   const errorType = ItineraryErrorType.ACTIVITY_NOT_ON_DAY_SCHEDULE;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_ResolveItineraryErrorMessage_TestScheduleWindowUnavailable_ExpectMessage', () => {
   const errorType = ItineraryErrorType.SCHEDULE_WINDOW_UNAVAILABLE;

   const message = ItineraryErrorTypes.resolveItineraryErrorMessage(errorType);

   assert.equal(
      message,
      Strings.itinerary.errors[ItineraryErrorTypes.ITINERARY_ERROR_MESSAGE_KEYS[errorType]]
   );
});


test('Test_BuildAnimalDraftEntry_TestMissingExhibit_ExpectNull', () => {
   const row = { species: 'Amur Tiger' };

   const entry = ScheduleItemController.buildAnimalDraftEntry(row);

   assert.equal(entry, null);
});


test('Test_BuildScheduleItemRequest_TestAnimalRow_ExpectPayload', () => {
   const species = 'Amur Tiger';
   const exhibit = 'Eurasia Wilds';
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const row = {
      species,
      exhibit,
      scheduleItemKind: itemType,
   };

   const request = ScheduleItemController.buildScheduleItemRequest(itemType, row, []);

   assert.deepEqual(request, {
      itemType,
      key: [species, exhibit].join(ScheduleItemKeySeparator.VALUE),
   });
});


test('Test_BuildScheduleItemRequest_TestAttractionRow_ExpectPayload', () => {
   const name = 'Zoomobile';
   const itemType = ScheduleItemKind.ATTRACTION.itemType;
   const row = {
      name,
      added_as_attraction: true,
      scheduleItemKind: itemType,
   };

   const request = ScheduleItemController.buildScheduleItemRequest(itemType, row, []);

   assert.deepEqual(request, { itemType, key: name });
});


test('Test_BuildScheduleItemRequest_TestTransportationRow_ExpectPayload', () => {
   const name = 'Zoomobile';
   const addedAsAttraction = false;
   const itemType = ScheduleItemKind.TRANSPORTATION.itemType;
   const row = {
      name,
      added_as_attraction: addedAsAttraction,
      scheduleItemKind: itemType,
   };

   const request = ScheduleItemController.buildScheduleItemRequest(itemType, row, []);

   assert.deepEqual(request, {
      itemType,
      key: new TransportationScheduleItemKey(name, addedAsAttraction).toWire(),
   });
});


test('Test_BuildScheduleItemRequest_TestEventTimes_ExpectTimes', () => {
   const itemType = 'lunch';
   const startTime = '10:00 AM';
   const durationMinutes = 20;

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


test('Test_BuildScheduleItemRequest_TestAnimalDuration_ExpectDuration', () => {
   const species = 'Amur Tiger';
   const exhibit = 'Eurasia Wilds';
   const itemType = ScheduleItemKind.ANIMAL.itemType;
   const durationMinutes = 20;
   const row = {
      species,
      exhibit,
      scheduleItemKind: itemType,
   };

   const request = ScheduleItemController.buildScheduleItemRequest(itemType, row, [], { durationMinutes });

   assert.deepEqual(request, {
      itemType,
      key: [species, exhibit].join(ScheduleItemKeySeparator.VALUE),
      durationMinutes,
   });
});


test('Test_ScheduleSelectedItineraryItem_TestAnimalSuccess_ExpectItineraryUpdated', async () => {
   const events = [];
   const itinerary = {
      date: visitDate,
      animals: [{ species, exhibit, start_time: '10:00' }],
      attractions: [],
      guardians_talks: [],
      wild_encounters: [],
   };
   globalThis.window.dispatchEvent = (event) => {
      if (event.type === 'tzg:itineraryUpdated') {
         events.push(event.detail?.itinerary ?? null);
      }

      return true;
   };
   globalThis.fetch = mockScheduleItemFetch({
      routes: {
         '/schedule-itinerary-item': {
            status: ItineraryErrorType.SUCCESS,
            reasons: [],
            itinerary,
         },
      },
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      emptyItinerary,
      ScheduleItemKind.ANIMAL.itemType,
      animalRow,
      []
   );
   const updated = events.at(Position.FIRST);

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(events.length, Position.SECOND);
   assert.equal(updated?.date, visitDate);
   assert.equal(updated?.animals?.length, Position.SECOND);
   assert.equal(updated?.animals?.at(Position.FIRST)?.species, species);
});


test('Test_ScheduleSelectedItineraryItem_TestEventType_ExpectRequestPayload', async () => {
   const requests = [];
   const itemType = 'lunch';
   const startTime = '1:30 PM';
   const durationMinutes = 15;
   globalThis.fetch = async (url, options = {}) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      return mockScheduleItemFetch()(url, options);
   };

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      emptyItinerary,
      itemType,
      null,
      [itemType],
      { startTime, durationMinutes }
   );
   const scheduleRequests = requests.filter((request) => request.url === '/schedule-itinerary-item');

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.deepEqual(scheduleRequests, [{
      url: '/schedule-itinerary-item',
      body: {
         itemType,
         key: '',
         startTime,
         durationMinutes,
         confirmingScheduleItemNotOnItinerary: false,
         confirmingAttractionOutsideOperatingHours: false,
         confirmingGuardiansTalkUnschedule: false,
         confirmingWildEncounterUnschedule: false,
         confirmingFixedTimeItemLongWait: false,
         confirmingGuardiansTalkWithoutAnimal: false,
      },
   }]);
});


test('Test_ScheduleSelectedItineraryItem_TestUnsetTypeWithAnimalRow_ExpectScheduled', async () => {
   const urls = [];
   globalThis.fetch = async (url, options = {}) => {
      urls.push(url);

      return mockScheduleItemFetch()(url, options);
   };

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      animalItinerary,
      '',
      animalRow,
      []
   );

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.deepEqual(urls, ['/get-itinerary-date', '/schedule-itinerary-item']);
});


test('Test_ScheduleSelectedItineraryItem_TestNoAvailableSlot_ExpectErrorWithoutRefresh', async () => {
   const errorType = ItineraryErrorType.NO_AVAILABLE_SLOT;
   globalThis.fetch = mockScheduleItemFetch({
      routes: {
         '/schedule-itinerary-item': {
            status: errorType,
            reasons: [],
         },
      },
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      animalItinerary,
      ScheduleItemKind.ANIMAL.itemType,
      animalRow,
      []
   );

   assert.equal(result.errorType, errorType);
});


test('Test_ScheduleSelectedItineraryItem_TestRequestedTimeNotAvailable_ExpectError', async () => {
   const errorType = ItineraryErrorType.REQUESTED_TIME_NOT_AVAILABLE;
   const startTime = '12:00 PM';
   globalThis.fetch = mockScheduleItemFetch({
      routes: {
         '/schedule-itinerary-item': {
            status: errorType,
            reasons: [],
         },
      },
   });

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      emptyItinerary,
      ScheduleItemKind.ANIMAL.itemType,
      animalRow,
      [],
      { startTime }
   );

   assert.equal(result.errorType, errorType);
});


test('Test_ScheduleSelectedItineraryItem_TestMissingVisitDate_ExpectDateSavedThenScheduled', async () => {
   const requests = [];
   globalThis.fetch = async (url, options = {}) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date: null });
      }

      if (url === '/get-zoo-hours') {
         return mockJsonResponse({
            hours: {
               openTime: '09:30',
               closeTime: '19:00',
            },
         });
      }

      if (url === '/set-itinerary') {
         return mockJsonResponse({
            status: ItineraryErrorType.SUCCESS,
            reasons: [],
            itinerary: {
               date: JSON.parse(options.body).date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            itinerary_config: {
               itinerary_error_types: { SUCCESS: ItineraryErrorType.SUCCESS },
            },
         });
      }

      if (url === '/schedule-itinerary-item') {
         return mockJsonResponse({ status: ItineraryErrorType.SUCCESS, reasons: [] });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const result = await ScheduleItemController.scheduleSelectedItineraryItem(
      { animals: [], attractions: [] },
      ScheduleItemKind.ANIMAL.itemType,
      animalRow,
      []
   );
   const setItinerary = requests.find((request) => request.url === '/set-itinerary');
   const lastRequest = requests.at(Position.LAST);

   assert.equal(result.errorType, ItineraryErrorType.SUCCESS);
   assert.equal(requests.some((request) => request.url === '/get-zoo-hours'), true);
   assert.equal(requests.some((request) => request.url === '/set-itinerary'), true);
   assert.ok(setItinerary?.body?.date);
   assert.equal(lastRequest?.url, '/schedule-itinerary-item');
});
