import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryClient } from '../../../scripts/api/itineraryClient.js';
import { ItineraryDiff } from '../../../scripts/itinerary/wizard/itineraryDiff.js';
import { ItineraryErrorTypes } from '../../../scripts/itinerary/itineraryErrorTypes.js';
import { ItineraryNormalizer } from '../../../scripts/itinerary/itineraryNormalizer.js';
import { ItinerarySearchContext } from '../../../scripts/itinerary/itinerarySearchContext.js';
import { ItineraryService } from '../../../scripts/itinerary/itineraryService.js';
import { ItineraryServiceSaveConfirmer } from '../../../scripts/itinerary/itineraryServiceSaveConfirmer.js';
import { ItineraryServiceSaver } from '../../../scripts/itinerary/itineraryServiceSaver.js';
import { ItineraryShape } from '../../../scripts/itinerary/itineraryShape.js';
import { ItineraryValidationResult } from '../../../scripts/itinerary/itineraryValidationResult.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_14 = VisitDateValidator.isoDateString(2026, 6, 14);
const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

test('Test_SaveItinerary_TestCancelledConfirmation_ExpectCancelledResult', async () => {
   const originalPayload = ItineraryShape.toSetItineraryPayload;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalDateRequest = ItineraryClient.getItineraryDateRequest;
   const date = DATE_2026_06_15;
   const selectedExhibits = ['Africa'];
   const cancelled = { cancelled: true };
   ItineraryShape.toSetItineraryPayload = () => ({ date });
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: false });
   ItineraryClient.getItineraryDateRequest = async () => ({ date });
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async () => cancelled;

   using cleanup = deferCleanup(() => {
      ItineraryShape.toSetItineraryPayload = originalPayload;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalConfirm;
      ItineraryClient.getItineraryDateRequest = originalDateRequest;
   });

   const result = await ItineraryServiceSaver.saveItinerary({ date }, {
      selectedExhibits,
      overridingConflictingGuardiansTalks: true,
   });

   assert.equal(result, cancelled);
});


test('Test_SaveItinerary_TestVisitTimeConfirmations_ExpectPayloadFlags', async () => {
   const originalPayload = ItineraryShape.toSetItineraryPayload;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalDateRequest = ItineraryClient.getItineraryDateRequest;
   const date = DATE_2026_06_15;
   const confirmingShortVisit = true;
   const confirmingEarlyAdmission = true;
   const payloads = [];
   ItineraryShape.toSetItineraryPayload = () => ({ date });
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: false });
   ItineraryClient.getItineraryDateRequest = async () => ({ date });
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async (payload) => {
      payloads.push(payload);
      return { cancelled: true };
   };

   using cleanup = deferCleanup(() => {
      ItineraryShape.toSetItineraryPayload = originalPayload;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalConfirm;
      ItineraryClient.getItineraryDateRequest = originalDateRequest;
   });

   await ItineraryServiceSaver.saveItinerary({ date }, {
      confirmingShortVisit,
      confirmingEarlyAdmission,
   });

   assert.equal(payloads[Position.FIRST].confirmingShortVisit, confirmingShortVisit);
   assert.equal(payloads[Position.FIRST].confirmingEarlyAdmission, confirmingEarlyAdmission);
});


test('Test_SaveItinerary_TestErrorType_ExpectThrowsResolvedMessage', async () => {
   const originalPayload = ItineraryShape.toSetItineraryPayload;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalDateRequest = ItineraryClient.getItineraryDateRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalResolve = ItineraryErrorTypes.resolveItineraryErrorMessage;
   const date = DATE_2026_06_15;
   const message = 'save failed';
   ItineraryShape.toSetItineraryPayload = () => ({ date });
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: null });
   ItineraryClient.getItineraryDateRequest = async () => ({ date });
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async () => ({
      cancelled: false,
      result: { errorType: 'boom' },
      diffBaseline: null,
   });
   ItineraryErrorTypes.isItinerarySuccess = () => false;
   ItineraryErrorTypes.resolveItineraryErrorMessage = () => message;

   using cleanup = deferCleanup(() => {
      ItineraryShape.toSetItineraryPayload = originalPayload;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalConfirm;
      ItineraryClient.getItineraryDateRequest = originalDateRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryErrorTypes.resolveItineraryErrorMessage = originalResolve;
   });

   await assert.rejects(
      () => ItineraryServiceSaver.saveItinerary({ date }),
      new RegExp(message)
   );
});


test('Test_SaveItinerary_TestDateChanged_ExpectDiffAppliedAndDispatched', async () => {
   const originalPayload = ItineraryShape.toSetItineraryPayload;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalDateRequest = ItineraryClient.getItineraryDateRequest;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDraft = ItineraryShape.normalizeItineraryDraft;
   const originalDiff = ItineraryDiff.buildItineraryDiff;
   const originalApply = ItineraryValidationResult.applyItineraryDiffToValidation;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   const date = DATE_2026_06_15;
   const issues = ['issue'];
   const adjustment = { kind: 'trim' };
   const dispatches = [];
   const applyCalls = [];
   const normalized = { date, itineraryConfig: { a: 1 } };
   ItineraryShape.toSetItineraryPayload = () => ({ date });
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: true });
   ItineraryClient.getItineraryDateRequest = async () => ({ date: DATE_2026_06_14 });
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async (payload) => {
      assert.deepEqual(payload.selectedExhibits, []);
      assert.equal(payload.temp, true);
      return {
         cancelled: false,
         result: {
            errorType: 'success',
            issues,
            adjustments: [adjustment],
         },
         diffBaseline: { date: DATE_2026_06_14 },
      };
   };
   ItineraryErrorTypes.isItinerarySuccess = () => true;
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;
   ItineraryShape.normalizeItineraryDraft = (draft) => draft;
   ItineraryDiff.buildItineraryDiff = () => ({ removed: [] });
   ItineraryValidationResult.applyItineraryDiffToValidation = (...args) => {
      applyCalls.push(args);
   };
   ItineraryService.dispatchItineraryUpdated = (itinerary) => {
      dispatches.push(itinerary);
   };

   using cleanup = deferCleanup(() => {
      ItineraryShape.toSetItineraryPayload = originalPayload;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalConfirm;
      ItineraryClient.getItineraryDateRequest = originalDateRequest;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryShape.normalizeItineraryDraft = originalDraft;
      ItineraryDiff.buildItineraryDiff = originalDiff;
      ItineraryValidationResult.applyItineraryDiffToValidation = originalApply;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });

   const result = await ItineraryServiceSaver.saveItinerary({ date });

   assert.equal(result, normalized);
   assert.deepEqual(result.saveIssues, issues);
   assert.equal(dispatches.length, 1);
   assert.deepEqual(applyCalls[Position.FIRST][Position.THIRD], { adjustments: [adjustment] });
});


test('Test_SaveItinerary_TestSameDate_ExpectNoDiff', async (t) => {
   const originalPayload = ItineraryShape.toSetItineraryPayload;
   const originalContext = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalDateRequest = ItineraryClient.getItineraryDateRequest;
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalSuccess = ItineraryErrorTypes.isItinerarySuccess;
   const originalNormalize = ItineraryNormalizer.normalizeItineraryFromApiResult;
   const originalDiff = ItineraryDiff.buildItineraryDiff;
   const originalDispatch = ItineraryService.dispatchItineraryUpdated;
   t.after(() => {
      ItineraryShape.toSetItineraryPayload = originalPayload;
      ItinerarySearchContext.getItineraryDateSearchContext = originalContext;
      ItineraryClient.getItineraryDateRequest = originalDateRequest;
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalConfirm;
      ItineraryErrorTypes.isItinerarySuccess = originalSuccess;
      ItineraryNormalizer.normalizeItineraryFromApiResult = originalNormalize;
      ItineraryDiff.buildItineraryDiff = originalDiff;
      ItineraryService.dispatchItineraryUpdated = originalDispatch;
   });
   const date = DATE_2026_06_15;
   const normalized = { date };
   const diffCalls = [];
   const dispatches = [];
   ItineraryShape.toSetItineraryPayload = () => ({ date });
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ temp: true });
   ItineraryClient.getItineraryDateRequest = async () => ({ date });
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async () => ({
      cancelled: false,
      result: { errorType: 'success', issues: [] },
      diffBaseline: null,
   });
   ItineraryErrorTypes.isItinerarySuccess = () => true;
   ItineraryNormalizer.normalizeItineraryFromApiResult = () => normalized;
   ItineraryDiff.buildItineraryDiff = (...args) => diffCalls.push(args);
   ItineraryService.dispatchItineraryUpdated = (itinerary) => dispatches.push(itinerary);

   const result = await ItineraryServiceSaver.saveItinerary({ date });

   assert.equal(result, normalized);
   assert.deepEqual(diffCalls, []);
   assert.deepEqual(dispatches, [normalized]);
});
