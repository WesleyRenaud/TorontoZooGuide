import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ItineraryClient } from '../../../scripts/api/itineraryClient.js';
import { ItineraryErrorTypes } from '../../../scripts/itinerary/itineraryErrorTypes.js';
import { ItineraryNormalizer } from '../../../scripts/itinerary/itineraryNormalizer.js';
import { ItinerarySearchContext } from '../../../scripts/itinerary/itinerarySearchContext.js';
import { ItineraryService } from '../../../scripts/itinerary/itineraryService.js';
import { ItineraryServiceHelper } from '../../../scripts/itinerary/itineraryServiceHelper.js';
import { ItineraryShape } from '../../../scripts/itinerary/itineraryShape.js';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installItineraryServiceTestHooks } from '../helpers/itineraryServiceTestSetup.mjs';
import { mockJsonResponse } from '../helpers/fetchMock.mjs';
import { ItineraryServiceSaver } from '../../../scripts/itinerary/itineraryServiceSaver.js';
import { ItineraryItemFormatter } from '../../../scripts/itinerary/panel/itineraryItemFormatter.js';
import {
   WildEncounterScheduleItemKey,
} from '../../../scripts/itinerary/selectors/wildEncounterSelector/wildEncounterScheduleItemKey.js';
import { StorageKeys } from '../../../scripts/itinerary/storageKeys.js';
import { ItineraryErrorType } from '../../../scripts/shared/enums/itineraryErrorType.js';
import {
   ItinerarySaveIssueItemType,
} from '../../../scripts/shared/enums/itinerarySaveIssueItemType.js';
import { Strings } from '../../../scripts/strings.js';
import { ItineraryServiceFormatter } from '../../../scripts/itinerary/itineraryServiceFormatter.js';

installItineraryServiceTestHooks();


function _withNoSavedItinerary(handler) {
   return async (url, options) => {
      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date: null }),
         };
      }

      return handler(url, options);
   };
}


test('Test_DispatchItineraryUpdated_TestItinerary_ExpectCustomEvent', () => {
   const events = [];
   const date = '2026-06-15';
   const itinerary = { date };
   window.dispatchEvent = (event) => {
      events.push(event);
      return true;
   };

   ItineraryService.dispatchItineraryUpdated(itinerary);

   assert.equal(events.length, 1);
   assert.equal(events[Position.FIRST].type, 'tzg:itineraryUpdated');
   assert.deepEqual(events[Position.FIRST].detail, { itinerary });
});


test('Test_DispatchScheduleItineraryItemResult_TestMissingItinerary_ExpectNoOp', () => {
   const original = ItineraryService.dispatchItineraryUpdated;
   const calls = [];
   ItineraryService.dispatchItineraryUpdated = (...args) => {
      calls.push(args);
   };

   using cleanup = deferCleanup(() => {
      ItineraryService.dispatchItineraryUpdated = original;
   });

   ItineraryService.dispatchScheduleItineraryItemResult({});

   assert.deepEqual(calls, []);
});


test('Test_DispatchScheduleItineraryItemResult_TestWithItinerary_ExpectNormalizedDispatch', () => {
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const date = '2026-06-15';
   const calls = [];
   ItineraryNormalizer.normalizeItineraryFromApiResult = (result) => ({
      ...result.itinerary,
      normalized: true,
   });
   ItineraryService.dispatchItineraryUpdated = (itinerary) => {
      calls.push(itinerary);
   };

   using cleanup = deferCleanup(() => {
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   ItineraryService.dispatchScheduleItineraryItemResult({
      itinerary: { date },
   });

   assert.deepEqual(calls, [{ date, normalized: true }]);
});


test('Test_GetItinerary_TestApiResult_ExpectNormalized', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.getItineraryRequest;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const date = '2026-06-15';
   const normalized = { date, animals: [] };
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: null });
   ItineraryClient.getItineraryRequest = async (temp) => {
      assert.equal(temp, null);
      return { itinerary: { date } };
   };
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.getItineraryRequest = originalRequest;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
   });

   const itinerary = await ItineraryService.getItinerary();

   assert.deepEqual(itinerary, normalized);
});


test('Test_GetZooHours_TestNull_ExpectNull', async () => {
   const date = null;

   const hours = await ItineraryService.getZooHours(date);

   assert.equal(hours, null);
});


test('Test_GetZooHours_TestEmpty_ExpectNull', async () => {
   const date = '';

   const hours = await ItineraryService.getZooHours(date);

   assert.equal(hours, null);
});


test('Test_GetZooHours_TestInvalidMonth_ExpectNull', async () => {
   const originalMonth = VisitDateValidator.getMonth;
   const originalDay = VisitDateValidator.getDay;
   const originalYear = VisitDateValidator.getYear;
   const date = '2026-06-15';
   VisitDateValidator.getMonth = () => null;
   VisitDateValidator.getDay = () => 15;
   VisitDateValidator.getYear = () => 2026;

   using cleanup = deferCleanup(() => {
      VisitDateValidator.getMonth = originalMonth;
      VisitDateValidator.getDay = originalDay;
      VisitDateValidator.getYear = originalYear;
   });

   const hours = await ItineraryService.getZooHours(date);

   assert.equal(hours, null);
});


test('Test_GetZooHours_TestValidDate_ExpectHours', async () => {
   const originalMonth = VisitDateValidator.getMonth;
   const originalDay = VisitDateValidator.getDay;
   const originalYear = VisitDateValidator.getYear;
   const originalRequest = ItineraryClient.getZooHoursRequest;
   const date = '2026-06-15';
   const day = 15;
   const month = 'JUN';
   const year = 2026;
   const openTime = '09:30';
   const closeTime = '19:00';
   VisitDateValidator.getMonth = () => month;
   VisitDateValidator.getDay = () => day;
   VisitDateValidator.getYear = () => year;
   ItineraryClient.getZooHoursRequest = async (payload) => {
      assert.deepEqual(payload, { day, month, year });
      return { hours: { openTime, closeTime } };
   };

   using cleanup = deferCleanup(() => {
      VisitDateValidator.getMonth = originalMonth;
      VisitDateValidator.getDay = originalDay;
      VisitDateValidator.getYear = originalYear;
      ItineraryClient.getZooHoursRequest = originalRequest;
   });

   const hours = await ItineraryService.getZooHours(date);

   assert.deepEqual(hours, { openTime, closeTime });
});


test('Test_ClearItinerary_TestSuccess_ExpectClearedEvents', async () => {
   const originalRequest = ItineraryClient.clearItineraryRequest;
   const originalEmpty = ItineraryNormalizer.createEmptyItinerary;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const events = [];
   const dispatches = [];
   const cleared = { success: true };
   const emptyItinerary = { date: null, animals: [] };
   ItineraryClient.clearItineraryRequest = async () => cleared;
   ItineraryNormalizer.createEmptyItinerary = () => emptyItinerary;
   ItineraryService.dispatchItineraryUpdated = (itinerary) => {
      dispatches.push(itinerary);
   };
   window.dispatchEvent = (event) => {
      events.push(event.type);
      return true;
   };

   using cleanup = deferCleanup(() => {
      ItineraryClient.clearItineraryRequest = originalRequest;
      ItineraryNormalizer.createEmptyItinerary = originalEmpty;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   const result = await ItineraryService.clearItinerary();

   assert.deepEqual(result, cleared);
   assert.deepEqual(events, ['tzg:itineraryCleared']);
   assert.deepEqual(dispatches, [emptyItinerary]);
});


test('Test_BulkScheduleItinerary_TestError_ExpectMessagePayload', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.bulkScheduleItineraryRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalResolve = ItineraryErrorTypes.resolveItineraryErrorMessage;
   const date = '2026-06-15';
   const errorType = 'fixedTimeItemLongWait';
   const message = 'long wait';
   const issues = [{ code: 'wait' }];
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: false });
   ItineraryClient.bulkScheduleItineraryRequest = async (_temp, options) => {
      assert.equal(options.confirmingFixedTimeItemLongWait, true);
      return { errorType, issues };
   };
   ItineraryErrorTypes.isItinerarySuccess = () => false;
   ItineraryErrorTypes.resolveItineraryErrorMessage = () => message;

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.bulkScheduleItineraryRequest = originalRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryErrorTypes.resolveItineraryErrorMessage = originalResolve;
   });

   const result = await ItineraryService.bulkScheduleItinerary({
      confirmingFixedTimeItemLongWait: true,
   });

   assert.equal(result.errorType, errorType);
   assert.equal(result.message, message);
   assert.deepEqual(result.issues, issues);
});


test('Test_BulkScheduleItinerary_TestSuccess_ExpectNormalizedItinerary', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.bulkScheduleItineraryRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const date = '2026-06-15';
   const issues = [];
   const normalized = { date, animals: [] };
   const dispatches = [];
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: null });
   ItineraryClient.bulkScheduleItineraryRequest = async () => ({
      errorType: 'success',
      itinerary: { date },
      issues,
   });
   ItineraryErrorTypes.isItinerarySuccess = () => true;
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;
   ItineraryService.dispatchItineraryUpdated = (itinerary) => {
      dispatches.push(itinerary);
   };

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.bulkScheduleItineraryRequest = originalRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   const result = await ItineraryService.bulkScheduleItinerary();

   assert.equal(result.itinerary, normalized);
   assert.deepEqual(result.issues, issues);
   assert.equal(dispatches.length, 1);
});


test('Test_UnscheduleAllItineraryItems_TestError_ExpectMessagePayload', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.unscheduleAllItineraryItemsRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalResolve = ItineraryErrorTypes.resolveItineraryErrorMessage;
   const date = '2026-06-15';
   const errorType = 'empty';
   const message = 'nothing scheduled';
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: null });
   ItineraryClient.unscheduleAllItineraryItemsRequest = async () => ({ errorType });
   ItineraryErrorTypes.isItinerarySuccess = () => false;
   ItineraryErrorTypes.resolveItineraryErrorMessage = () => message;

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.unscheduleAllItineraryItemsRequest = originalRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryErrorTypes.resolveItineraryErrorMessage = originalResolve;
   });

   const result = await ItineraryService.unscheduleAllItineraryItems();

   assert.equal(result.errorType, errorType);
   assert.equal(result.message, message);
});


test('Test_UnscheduleAllItineraryItems_TestSuccess_ExpectNormalizedItinerary', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.unscheduleAllItineraryItemsRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const date = '2026-06-15';
   const normalized = { date };
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: null });
   ItineraryErrorTypes.isItinerarySuccess = () => true;
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;
   ItineraryService.dispatchItineraryUpdated = () => {};
   ItineraryClient.unscheduleAllItineraryItemsRequest = async () => ({
      errorType: 'success',
      itinerary: { date },
   });

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.unscheduleAllItineraryItemsRequest = originalRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   const result = await ItineraryService.unscheduleAllItineraryItems();

   assert.deepEqual(result, { itinerary: normalized });
});


test('Test_AcceptItinerary_TestKeepLists_ExpectNormalized', async () => {
   const originalFetchDate = ItineraryServiceHelper.fetchSavedItineraryVisitDate;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalRequest = ItineraryClient.acceptItineraryRequest;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const date = '2026-06-15';
   const animalsToKeep = ['Lion'];
   const attractionsToKeep = ['Carousel'];
   const normalized = { date, accepted: true };
   const dispatches = [];
   ItineraryServiceHelper.fetchSavedItineraryVisitDate = async () => date;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: true });
   ItineraryClient.acceptItineraryRequest = async (temp, keep) => {
      assert.equal(temp, true);
      assert.deepEqual(keep, { animalsToKeep, attractionsToKeep });
      return { itinerary: { date } };
   };
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;
   ItineraryService.dispatchItineraryUpdated = (itinerary) => {
      dispatches.push(itinerary);
   };

   using cleanup = deferCleanup(() => {
      ItineraryServiceHelper.fetchSavedItineraryVisitDate = originalFetchDate;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.acceptItineraryRequest = originalRequest;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   const itinerary = await ItineraryService.acceptItinerary({
      animalsToKeep,
      attractionsToKeep,
   });

   assert.deepEqual(itinerary, normalized);
   assert.equal(dispatches.length, 1);
});


test('Test_HasActiveItinerary_TestActiveWithContent_ExpectTrue', async () => {
   const originalGet = ItineraryService.getItinerary;
   const originalHas = ItineraryShape.hasSavedItineraryContent;
   ItineraryService.getItinerary = async () => ({ isActive: true });
   ItineraryShape.hasSavedItineraryContent = () => true;

   using cleanup = deferCleanup(() => {
      ItineraryService.getItinerary = originalGet;
      ItineraryShape.hasSavedItineraryContent = originalHas;
   });

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, true);
});


test('Test_HasActiveItinerary_TestNoContent_ExpectFalse', async () => {
   const originalGet = ItineraryService.getItinerary;
   const originalHas = ItineraryShape.hasSavedItineraryContent;
   ItineraryService.getItinerary = async () => ({ isActive: true });
   ItineraryShape.hasSavedItineraryContent = () => false;

   using cleanup = deferCleanup(() => {
      ItineraryService.getItinerary = originalGet;
      ItineraryShape.hasSavedItineraryContent = originalHas;
   });

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, false);
});


test('Test_HasActiveItinerary_TestInactiveWithContent_ExpectFalse', async () => {
   const originalGet = ItineraryService.getItinerary;
   const originalHas = ItineraryShape.hasSavedItineraryContent;
   ItineraryService.getItinerary = async () => ({ isActive: false });
   ItineraryShape.hasSavedItineraryContent = () => true;

   using cleanup = deferCleanup(() => {
      ItineraryService.getItinerary = originalGet;
      ItineraryShape.hasSavedItineraryContent = originalHas;
   });

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, false);
});


test('Test_ItineraryService_TestItineraryServiceGetItineraryNormalizesSavedItineraryResponses_ExpectOk', async () => {
   const date = '2026-06-15';
   const species = 'African Lion';
   const exhibit = 'African Savanna';
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/get-itinerary') {
         return mockJsonResponse({
            itinerary: {
               date,
               animals: [{ species, exhibit }],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            itineraryConfig: {
               isActive: true,
            },
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const itinerary = await ItineraryService.getItinerary();

   assert.equal(itinerary.date, date);
   assert.equal(itinerary.animals[Position.FIRST].species, species);
   assert.equal(itinerary.isActive, true);
});


test('Test_GetZooHours_TestInvalidDate_ExpectNull', async () => {
   const date = 'not-a-date';

   const hours = await ItineraryService.getZooHours(date);

   assert.equal(hours, null);
});


test('Test_ItineraryService_TestItineraryServiceClearItineraryDispatchesClearedItineraryEvents_ExpectOk', async () => {
   const events = [];
   const cleared = { success: true };
   window.addEventListener = (type, handler) => {
      window.__handler = handler;
   };
   window.dispatchEvent = (event) => {
      events.push(event.type);
      return true;
   };
   globalThis.fetch = async (url) => {
      assert.equal(url, '/clear-itinerary');
      return mockJsonResponse(cleared);
   };

   const result = await ItineraryService.clearItinerary();

   assert.deepEqual(events, ['tzg:itineraryCleared', 'tzg:itineraryUpdated']);
   assert.deepEqual(result, cleared);
});


test('Test_ItineraryService_TestItineraryServiceBulkScheduleItineraryReturnsNormalizedItineraryAndIssues_ExpectOk', async () => {
   const date = '2026-06-15';
   const species = 'African Lion';
   const issueCode = 'bulkScheduleItineraryNotEnoughTime';
   globalThis.fetch = async (url, options) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/bulk-schedule-itinerary') {
         assert.deepEqual(JSON.parse(options.body), {
            temp: null,
            confirmingFixedTimeItemLongWait: false,
         });
         return mockJsonResponse({
            status: 'success',
            itinerary: {
               date,
               animals: [{ species, exhibit: 'African Savanna' }],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            reasons: [{ code: issueCode, items: [] }],
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const result = await ItineraryService.bulkScheduleItinerary();

   assert.equal(result.itinerary.animals[Position.FIRST].species, species);
   assert.equal(result.issues[Position.FIRST].code, issueCode);
});


test('Test_ItineraryService_TestItineraryServiceAcceptItineraryKeepsSelectedAnimalsAndAttractions_ExpectOk', async () => {
   const date = '2026-06-15';
   const species = 'African Lion';
   const attractionName = 'Zoomobile';
   globalThis.fetch = async (url, options) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/accept-itinerary') {
         assert.deepEqual(JSON.parse(options.body), {
            temp: null,
            animalsToKeep: [species],
            attractionsToKeep: [attractionName],
         });

         return mockJsonResponse({
            itinerary: {
               date,
               animals: [{ species, exhibit: 'African Savanna' }],
               attractions: [{ name: attractionName }],
               guardians_talks: [],
               wild_encounters: [],
            },
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const itinerary = await ItineraryService.acceptItinerary({
      animalsToKeep: [species],
      attractionsToKeep: [attractionName],
   });

   assert.equal(itinerary.animals[Position.FIRST].species, species);
   assert.equal(itinerary.attractions[Position.FIRST].name, attractionName);
});


test('Test_ItineraryService_TestItineraryServiceHasActiveItineraryIsTrueWhenOnlyAVisit_ExpectOk', async () => {
   const date = '2026-06-15';
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/get-itinerary') {
         return mockJsonResponse({
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            itineraryConfig: {},
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, true);
});


test('Test_ItineraryService_TestItineraryServiceHasActiveItineraryIsFalseWhenNoItineraryIs_ExpectOk', async () => {
   const date = null;
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/get-itinerary') {
         return mockJsonResponse({
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            itineraryConfig: {},
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, false);
});


test('Test_ItineraryService_TestItineraryServiceHasActiveItineraryIsTrueWhenItineraryIsActive_ExpectOk', async () => {
   const date = '2026-06-15';
   const species = 'African Lion';
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return mockJsonResponse({ date });
      }

      if (url === '/get-itinerary') {
         return mockJsonResponse({
            itinerary: {
               date,
               animals: [{ species, exhibit: 'African Savanna' }],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
            itineraryConfig: {
               isActive: true,
            },
         });
      }

      throw new Error(`Unexpected fetch: ${url}`);
   };

   const isActive = await ItineraryService.hasActiveItinerary();

   assert.equal(isActive, true);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryIncludesSelectedExhibitsInTheBackend_ExpectOk', async () => {
   const date = '2026-06-15';
   const africaSavanna = 'Africa Savanna';
   const eurasia = 'Eurasia';
   const selectedExhibits = [africaSavanna, eurasia];
   const draft = {
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   };
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([africaSavanna, '  ', eurasia])
   );
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      assert.equal(url, '/set-itinerary');
      assert.deepEqual(JSON.parse(options.body), {
         date,
         arrivalTime: '',
         departureTime: '',
         animals: draft.animals,
         attractions: draft.attractions,
         transportations: [],
         guardiansTalks: draft.guardiansTalks,
         wildEncounters: draft.wildEncounters,
         selectedExhibits,
         temp: null,
         overridingConflictingGuardiansTalks: false,
         confirmingShortVisit: false,
         confirmingEarlyAdmission: false,
      });

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            itinerary: {
               date,
               animals: draft.animals,
               attractions: draft.attractions,
               guardians_talks: draft.guardiansTalks,
               wild_encounters: draft.wildEncounters,
            },
            reasons: [],
         }),
      };
   });

   await ItineraryServiceSaver.saveItinerary(draft, { selectedExhibits });
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryOmitsSelectedExhibitsByDefault_ExpectOk', async () => {
   const date = '2026-06-15';
   const africaSavanna = 'Africa Savanna';
   const draft = {
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   };
   localStorage.setItem(
      StorageKeys.SELECTED_EXHIBITS_KEY,
      JSON.stringify([africaSavanna])
   );
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      assert.equal(url, '/set-itinerary');
      assert.deepEqual(JSON.parse(options.body).selectedExhibits, []);

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            itinerary: {
               date,
               animals: draft.animals,
               attractions: draft.attractions,
               guardians_talks: draft.guardiansTalks,
               wild_encounters: draft.wildEncounters,
            },
            reasons: [],
         }),
      };
   });

   await ItineraryServiceSaver.saveItinerary(draft);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryConfirmsBeforeSavingAGuardiansTalk_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const talkName = 'Komodo Dragon';
   const startTime = '2:00 PM';
   const location = 'Australasia Pavilion';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WITHOUT_ANIMAL: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
      },
      suppressed_error_types: [],
   };
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: itineraryConfig.suppressed_error_types,
   });
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingGuardiansTalkWithoutAnimal
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
            reasons: isConfirmed ? [] : [{
               code: ItineraryErrorType.GUARDIANS_TALK_WITHOUT_ANIMAL,
               items: [{
                  name: talkName,
                  item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                  start_time: startTime,
                  location,
               }],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.guardiansTalkWithoutAnimalMessage(
         talkName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingGuardiansTalkWithoutAnimal, undefined);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkWithoutAnimal, true);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryConfirmsBeforeSavingAnAttractionWithout_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-20';
   const attractionName = 'Kangaroo Walk-Thru';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         ATTRACTION_WITHOUT_ANIMAL: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
      },
      suppressed_error_types: [],
   };
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: itineraryConfig.suppressed_error_types,
   });
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingAttractionWithoutAnimal
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
            reasons: isConfirmed ? [] : [{
               code: ItineraryErrorType.ATTRACTION_WITHOUT_ANIMAL,
               items: [{
                  name: attractionName,
                  item_type: ItinerarySaveIssueItemType.ATTRACTION,
               }],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [attractionName],
      guardiansTalks: [],
      wildEncounters: [],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage?.textContent,
      `The ${attractionName} attraction does not match an animal on your itinerary. Do you still want to keep it on your plan?`
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingAttractionWithoutAnimal, undefined);
   assert.equal(requests[Position.SECOND].body.confirmingAttractionWithoutAnimal, true);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryConfirmsBeforeSavingAGuardiansTalkThatUnschedulesItems_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const talkName = 'African Lion';
   const startTime = '10:00';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
      },
      suppressed_error_types: [],
   };
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingGuardiansTalkUnschedule
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
            reasons: isConfirmed ? [] : [{
               code: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
               items: [{
                  name: talkName,
                  item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                  start_time: startTime,
               }],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.guardiansTalkRescheduleMessage(
         talkName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingGuardiansTalkUnschedule, undefined);
   assert.equal(requests[Position.SECOND].body.confirmingGuardiansTalkUnschedule, true);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryReturnsCancelledWhenGuardiansTalkReschedule_ExpectOk', async () => {
   const date = '2026-06-15';
   const talkName = 'Arctic Wolf';
   const startTime = '11:00';
   const errorType = ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS;
   const issueItem = {
      name: talkName,
      item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
      start_time: startTime,
   };
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS: errorType,
      },
      suppressed_error_types: [],
   };
   globalThis.fetch = async () => ({
      ok: true,
      status: 200,
      statusText: 'OK',
      text: async () => JSON.stringify({
         status: errorType,
         reasons: [{
            code: errorType,
            items: [issueItem],
         }],
         itinerary_config: itineraryConfig,
         itinerary: {
            date,
            animals: [],
            attractions: [],
            guardians_talks: [],
            wild_encounters: [],
         },
      }),
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.tzg-popup-cancel')?.click();
   const result = await savePromise;

   assert.equal(result.cancelled, true);
   assert.equal(result.issues[Position.FIRST].code, errorType);
   assert.equal(result.issues[Position.FIRST].type, errorType);
   assert.deepEqual(result.issues[Position.FIRST].items, [issueItem]);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryConfirmsBeforeSavingAWildEncounter_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const encounterName = 'African Rainforest';
   const startTime = '14:00';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS: ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
      },
      suppressed_error_types: [],
   };
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingWildEncounterUnschedule
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
            reasons: isConfirmed ? [] : [{
               code: ItineraryErrorType.WILD_ENCOUNTER_WILL_UNSCHEDULE_ITEMS,
               items: [{
                  name: encounterName,
                  item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
                  start_time: startTime,
               }],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [{ name: encounterName }],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const popupMessage = document.querySelector('.tzg-popup-message');

   assert.equal(
      popupMessage.textContent,
      Strings.itinerary.confirmation.wildEncounterRescheduleMessage(
         encounterName,
         ItineraryItemFormatter.formatClockTime(startTime)
      )
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.confirmingWildEncounterUnschedule, undefined);
   assert.equal(requests[Position.SECOND].body.confirmingWildEncounterUnschedule, true);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryResolvesScheduleTimeConflictsBeforeUnschedule_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const talkName = 'African Lion';
   const encounterName = 'African Rainforest';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
         GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS: ItineraryErrorType.GUARDIANS_TALK_WILL_UNSCHEDULE_ITEMS,
      },
      suppressed_error_types: [],
   };
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: itineraryConfig.suppressed_error_types,
   });
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const body = requests.at(Position.LAST)?.body ?? {};

      if (body.overridingConflictingGuardiansTalks) {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary_config: itineraryConfig,
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [{ name: talkName }],
                  wild_encounters: [],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
            reasons: [{
               code: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
               items: [
                  {
                     name: talkName,
                     item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                     start_time: '14:00',
                     end_time: '14:30',
                     location: 'Africa Savanna',
                  },
                  {
                     name: encounterName,
                     item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
                     start_time: '14:00',
                     end_time: '14:45',
                     meeting_spot: 'Wild Encounter - Africa Meeting Spot',
                  },
               ],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [{ name: encounterName }],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const conflictTitle = document.querySelector('.itin-top-title');

   assert.equal(
      conflictTitle.textContent,
      Strings.itinerary.confirmation.saveIssuesTitle
   );

   document.querySelector('.itin-save-issue-select-btn')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.FIRST].body.overridingConflictingGuardiansTalks, false);
   assert.equal(requests[Position.SECOND].body.overridingConflictingGuardiansTalks, true);
   assert.equal(requests[Position.SECOND].body.guardiansTalks.length, 1);
   assert.equal(requests[Position.SECOND].body.guardiansTalks[Position.FIRST].name, talkName);
   assert.deepEqual(requests[Position.SECOND].body.wildEncounters, []);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryDoesNotDiffUnselectedScheduleConflicts_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const talkName = 'Highland Cattle';
   const encounterName = 'Grizzly Bear';
   const encounterStart = '13:00';
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
      },
      suppressed_error_types: [],
   };
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: itineraryConfig.suppressed_error_types,
   });
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const body = requests.at(Position.LAST)?.body ?? {};

      if (body.overridingConflictingGuardiansTalks) {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary_config: itineraryConfig,
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [{ name: encounterName }],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
            reasons: [{
               code: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
               items: [
                  {
                     name: talkName,
                     item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                     start_time: encounterStart,
                     end_time: '13:30',
                     location: 'Eurasia Wilds',
                  },
                  {
                     name: encounterName,
                     item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
                     start_time: encounterStart,
                     end_time: '13:45',
                     meeting_spot: 'Wild Encounter - Americas Meeting Spot',
                  },
               ],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [{ name: encounterName, start_time: encounterStart }],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.body.querySelectorAll('.itin-save-issue-select-btn')[Position.SECOND]?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const result = await savePromise;

   assert.equal(requests.length, 2);
   assert.equal(requests[Position.SECOND].body.overridingConflictingGuardiansTalks, true);
   assert.deepEqual(requests[Position.SECOND].body.guardiansTalks, []);
   assert.equal(
      requests[Position.SECOND].body.wildEncounters[Position.FIRST],
      new WildEncounterScheduleItemKey(encounterName, encounterStart).toWire()
   );
   assert.deepEqual(result.validation.removed.guardiansTalks, []);
   assert.equal(result.validation.hasChanges, false);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryPreservesSavedAnimalsOnConflictRetry_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-15';
   const species = 'African Lion';
   const exhibit = 'Africa Savanna';
   const talkName = 'Nile Soft-Shelled Turtle';
   const encounterName = 'Guardians of White Rhinos';
   const scheduledAnimal = {
      species,
      exhibit,
      start_time: '14:30',
      end_time: '14:45',
   };
   const itineraryConfig = {
      itinerary_error_types: {
         SUCCESS: 'success',
         GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
      },
      suppressed_error_types: [],
   };
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: itineraryConfig.suppressed_error_types,
   });
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      const body = requests.at(Position.LAST)?.body ?? {};

      if (body.overridingConflictingGuardiansTalks) {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary_config: itineraryConfig,
               itinerary: {
                  date,
                  animals: [scheduledAnimal],
                  attractions: [],
                  guardians_talks: [{ name: talkName }],
                  wild_encounters: [],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: ItineraryErrorType.GUARDIANS_TALK_WILD_ENCOUNTER_TIME_CONFLICT,
            reasons: [{
               code: ItineraryErrorType.WILD_ENCOUNTER_TIME_CONFLICT,
               items: [
                  {
                     name: talkName,
                     item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                     start_time: '14:00',
                     end_time: '14:30',
                     location: 'African Rainforest Pavilion',
                  },
                  {
                     name: encounterName,
                     item_type: ItinerarySaveIssueItemType.WILD_ENCOUNTER,
                     start_time: '14:00',
                     end_time: '14:45',
                     meeting_spot: 'Wild Encounter - Penguin Meeting Spot',
                  },
               ],
            }],
            itinerary_config: itineraryConfig,
            itinerary: {
               date,
               animals: [scheduledAnimal],
               attractions: [],
               guardians_talks: [{ name: talkName }],
               wild_encounters: [],
            },
         }),
      };
   });

   const savePromise = ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [],
      guardiansTalks: [{ name: talkName }],
      wildEncounters: [{ name: encounterName }],
   });
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.itin-save-issue-select-btn')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await savePromise;

   assert.equal(requests.length, 2);
   assert.deepEqual(requests[Position.SECOND].body.animals, [{ species, exhibit }]);
});


test('Test_ItineraryServiceSave_TestItineraryServiceSaveSaveItineraryDoesNotDiffAlsoTransportationAttractions_ExpectOk', async () => {
   const date = '2026-08-17';
   const name = 'Zoomobile';
   const addedAsAttraction = true;
   globalThis.fetch = _withNoSavedItinerary(async (url, options) => {
      assert.equal(url, '/set-itinerary');
      assert.deepEqual(JSON.parse(options.body).transportations, [{
         name,
         added_as_attraction: addedAsAttraction,
      }]);

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: 'success',
            reasons: [],
            itinerary: {
               date,
               animals: [],
               attractions: [],
               transportations: [{
                  name,
                  added_as_attraction: addedAsAttraction,
                  likelihood: 100,
               }],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   });

   const result = await ItineraryServiceSaver.saveItinerary({
      date,
      animals: [],
      attractions: [{ name, addedAsAttraction }],
      guardiansTalks: [],
      wildEncounters: [],
   });

   assert.deepEqual(result.validation.removed.attractions, []);
   assert.equal(result.validation.hasChanges, false);
});


test('Test_ItineraryServiceTime_TestSetArrivalTimeConfirmsOverflowKeepBeforeRetrying_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-20';
   const arrivalTime = '11:00 AM';
   const talkName = 'African Lion';
   const talkStart = '10:00 AM';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body),
      });

      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      const isConfirmed = Boolean(
         requests.at(Position.LAST).body.confirmingVisitWindowOverflow
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed
               ? ItineraryErrorType.SUCCESS
               : ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
            reasons: isConfirmed
               ? []
               : [
                  {
                     code: ItineraryErrorType.SCHEDULED_ITEM_OUTSIDE_VISIT_HOURS,
                     items: [
                        {
                           name: talkName,
                           item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
                           start_time: talkStart,
                           end_time: '10:30 AM',
                        },
                     ],
                  },
               ],
            itinerary: {
               date,
               arrival_time: isConfirmed ? arrivalTime : '',
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const setPromise = ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(
      document.querySelector('.itin-save-issue-conflict-message').textContent,
      Strings.itinerary.confirmation.visitWindowOverflowMessage
   );

   document.querySelector('.tzg-popup-confirm').click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await setPromise;
   const setRequests = requests.filter((request) => (
      request.url === '/set-itinerary-arrival-time'
   ));

   assert.equal(setRequests.length, 2);
   assert.deepEqual(setRequests[Position.SECOND].body, {
      arrivalTime,
      confirmingShortVisit: false,
      confirmingEarlyAdmission: false,
      confirmingVisitWindowOverflow: true,
      keptVisitWindowOverflowItems: [
         {
            name: talkName,
            item_type: ItinerarySaveIssueItemType.GUARDIANS_TALK,
            start_time: talkStart,
         },
      ],
   });
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimeConfirmsEarlyAdmissionWarningBeforeRetrying_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-20';
   const arrivalTime = '09:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options.body ?? '{}'),
      });

      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingEarlyAdmission
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : 'earlyAdmissionRequiresMembership',
            reasons: [],
            itinerary: {
               date,
               arrival_time: isConfirmed ? arrivalTime : '',
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const setPromise = ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(
      document.querySelector('.tzg-popup-message').textContent,
      Strings.itinerary.confirmation.earlyAdmissionMessage
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await setPromise;
   const setRequests = requests.filter((request) => (
      request.url === '/set-itinerary-arrival-time'
   ));

   assert.equal(setRequests.length, 2);
   assert.deepEqual(setRequests[Position.FIRST].body, {
      arrivalTime,
      confirmingShortVisit: false,
      confirmingEarlyAdmission: false,
      confirmingVisitWindowOverflow: false,
      keptVisitWindowOverflowItems: [],
   });
   assert.deepEqual(setRequests[Position.SECOND].body, {
      arrivalTime,
      confirmingShortVisit: false,
      confirmingEarlyAdmission: true,
      confirmingVisitWindowOverflow: false,
      keptVisitWindowOverflowItems: [],
   });
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryDepartureTimeConfirmsShortVisitWarningBeforeRetrying_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-20';
   const departureTime = '16:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options?.body ?? '{}'),
      });

      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      const isConfirmed = Boolean(
         requests.at(Position.LAST)?.body?.confirmingShortVisit
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : 'arrivalDepartureTooClose',
            reasons: [],
            itinerary: {
               date,
               departure_time: isConfirmed ? departureTime : '',
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const setPromise = ItineraryServiceFormatter.setItineraryDepartureTime(departureTime);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });

   assert.equal(
      document.querySelector('.tzg-popup-message').textContent,
      Strings.itinerary.confirmation.shortVisitMessage
   );

   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await setPromise;
   const setRequests = requests.filter((request) => (
      request.url === '/set-itinerary-departure-time'
   ));

   assert.equal(setRequests.length, 2);
   assert.deepEqual(setRequests[Position.SECOND].body, {
      departureTime,
      confirmingShortVisit: true,
      confirmingVisitWindowOverflow: false,
      keptVisitWindowOverflowItems: [],
   });
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimeRejectsWhenTheVisitorCancelsConfirmation_ExpectOk', async () => {
   const date = '2026-06-20';
   const arrivalTime = '09:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: 'earlyAdmissionRequiresMembership',
            reasons: [],
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const setPromise = ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   document.querySelector('.tzg-popup-cancel')?.click();

   await assert.rejects(
      setPromise,
      /Itinerary time change cancelled/
   );
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimeThrowsForNonConfirmationErrors_ExpectOk', async () => {
   const date = '2026-06-20';
   const arrivalTime = '09:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: 'timeOutOfBounds',
            reasons: [],
         }),
      };
   };

   await assert.rejects(
      ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime),
      /outside operating hours/i
   );
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimeReturnsTheRawAPIResultWhen_ExpectOk', async () => {
   const date = '2026-06-20';
   const arrivalTime = '09:30';
   const errorType = 'success';
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: errorType,
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: errorType,
            reasons: [],
         }),
      };
   };

   const result = await ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);

   assert.equal(result.errorType, errorType);
   assert.equal(result.itinerary, undefined);
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimePersistsWarningSuppressionWhenDoNot_ExpectOk', async () => {
   const requests = [];
   const date = '2026-06-20';
   const arrivalTime = '09:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url, options) => {
      requests.push({
         url,
         body: JSON.parse(options?.body ?? '{}'),
      });

      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      if (url === '/suppress-itinerary-warning') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ status: 'success' }),
         };
      }

      const isConfirmed = Boolean(
         requests.filter((request) => request.url === '/set-itinerary-arrival-time').at(Position.LAST)?.body?.confirmingEarlyAdmission
      );

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: isConfirmed ? 'success' : 'earlyAdmissionRequiresMembership',
            reasons: [],
            itinerary: {
               date,
               arrival_time: isConfirmed ? arrivalTime : '',
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const setPromise = ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   const doNotShowAgainLabel = document.querySelector('.tzg-popup-do-not-show-again');
   const checkbox = doNotShowAgainLabel?.children?.find(
      (child) => child.tagName === 'input'
   );

   assert.ok(checkbox);
   checkbox.checked = true;
   document.querySelector('.tzg-popup-confirm')?.click();
   await new Promise((resolve) => {
      setTimeout(resolve, 0);
   });
   await setPromise;

   assert.equal(
      requests.some((request) => request.url === '/suppress-itinerary-warning'),
      true
   );
});


test('Test_ItineraryServiceTime_TestItineraryServiceTimeSetItineraryArrivalTimeRejectsWhenTheConfirmedRetryFails_ExpectOk', async () => {
   let arrivalRequestCount = 0;
   const date = '2026-06-20';
   const arrivalTime = '09:00';
   ItineraryErrorTypes.syncSuppressedItineraryErrorTypes({
      suppressedErrorTypes: [],
   });
   globalThis.fetch = async (url) => {
      if (url === '/get-itinerary-date') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({ date }),
         };
      }

      if (url === '/get-itinerary') {
         return {
            ok: true,
            status: 200,
            statusText: 'OK',
            text: async () => JSON.stringify({
               status: 'success',
               reasons: [],
               itinerary: {
                  date,
                  animals: [],
                  attractions: [],
                  guardians_talks: [],
                  wild_encounters: [],
               },
            }),
         };
      }

      assert.equal(url, '/set-itinerary-arrival-time');

      arrivalRequestCount += 1;

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: arrivalRequestCount === 1
               ? 'earlyAdmissionRequiresMembership'
               : 'timeOutOfBounds',
            reasons: [],
            itinerary: {
               date,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   await assert.rejects(async () => {
      const setPromise = ItineraryServiceFormatter.setItineraryArrivalTime(arrivalTime);

      await new Promise((resolve) => {
         setTimeout(resolve, 0);
      });

      document.querySelector('.tzg-popup-confirm')?.click();

      await setPromise;
   }, /outside operating hours/i);
});


test('Test_ItineraryServiceTime_TestDepartureTimeDropsTalkSameDate_ExpectDispatchedWithoutChanges', async () => {
   const updates = [];
   const requestedUrls = [];
   const date = '2026-06-15';
   const arrivalTime = '09:30';
   const departureTime = '16:15';
   window.dispatchEvent = (event) => {
      if (event.type === 'tzg:itineraryUpdated') {
         updates.push(event.detail.itinerary);
      }

      return true;
   };
   globalThis.fetch = async (url) => {
      requestedUrls.push(url);

      return {
         ok: true,
         status: 200,
         statusText: 'OK',
         text: async () => JSON.stringify({
            status: 'success',
            reasons: [],
            itinerary: {
               date,
               arrival_time: arrivalTime,
               departure_time: departureTime,
               animals: [],
               attractions: [],
               guardians_talks: [],
               wild_encounters: [],
            },
         }),
      };
   };

   const result = await ItineraryServiceFormatter.setItineraryDepartureTime(departureTime);

   assert.deepEqual(requestedUrls, ['/set-itinerary-departure-time']);
   assert.equal(result.validation.hasChanges, false);
   assert.deepEqual(updates, [result]);
});
