import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryClient } from '../../../scripts/api/itineraryClient.js';
import { ItineraryConfirmationResult } from '../../../scripts/itinerary/itineraryConfirmationResult.js';
import { ItineraryErrorTypes } from '../../../scripts/itinerary/itineraryErrorTypes.js';
import { ItineraryServiceSaveConfirmer } from '../../../scripts/itinerary/itineraryServiceSaveConfirmer.js';
import { AttractionWithoutAnimalFragment } from '../../../scripts/itinerary/panel/attractionWithoutAnimalFragment.js';
import { EarlyAdmissionFragment } from '../../../scripts/itinerary/panel/earlyAdmissionFragment.js';
import { FixedTimeItemLongWaitFragment } from '../../../scripts/itinerary/panel/fixedTimeItemLongWaitFragment.js';
import { GuardiansTalkUnscheduleFragment } from '../../../scripts/itinerary/panel/guardiansTalkUnscheduleFragment.js';
import { GuardiansTalkWithoutAnimalFragment } from '../../../scripts/itinerary/panel/guardiansTalkWithoutAnimalFragment.js';
import { ItineraryBuildWarningsFragment } from '../../../scripts/itinerary/panel/itineraryBuildWarningsFragment.js';
import { ScheduleTimeConflictFragment } from '../../../scripts/itinerary/panel/scheduleTimeConflictFragment.js';
import { ShortVisitFragment } from '../../../scripts/itinerary/panel/shortVisitFragment.js';
import { VisitWindowOverflowFragment } from '../../../scripts/itinerary/panel/visitWindowOverflowFragment.js';
import { WildEncounterUnscheduleFragment } from '../../../scripts/itinerary/panel/wildEncounterUnscheduleFragment.js';
import { WildEncounterConflictResolver } from '../../../scripts/itinerary/wizard/wildEncounterConflictResolver.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const DATE_2026_06_15 = VisitDateValidator.isoDateString(2026, 6, 15);

function _stubErrorTypeChecks(activeType) {
   const originals = {
      success: ItineraryErrorTypes.isItinerarySuccess,
      conflict: ItineraryErrorTypes.requiresGuardiansTalkWildEncounterTimeConflictConfirmation,
      unschedule: ItineraryErrorTypes.requiresGuardiansTalkUnscheduleConfirmation,
      talkWithout: ItineraryErrorTypes.requiresGuardiansTalkWithoutAnimalConfirmation,
      attractionWithout: ItineraryErrorTypes.requiresAttractionWithoutAnimalConfirmation,
      longWait: ItineraryErrorTypes.requiresFixedTimeItemLongWaitConfirmation,
      wildUnschedule: ItineraryErrorTypes.requiresWildEncounterUnscheduleConfirmation,
      shortVisit: ItineraryErrorTypes.requiresShortVisitConfirmation,
      earlyAdmission: ItineraryErrorTypes.requiresEarlyAdmissionConfirmation,
      overflow: ItineraryErrorTypes.requiresVisitWindowOverflowConfirmation,
      multiWarnings: ItineraryBuildWarningsFragment.hasMultipleItineraryBuildWarnings,
   };

   ItineraryErrorTypes.isItinerarySuccess = (type) => type === 'success';
   ItineraryErrorTypes.requiresGuardiansTalkWildEncounterTimeConflictConfirmation = (type) => (
      type === 'conflict' && activeType === 'conflict'
   );
   ItineraryErrorTypes.requiresGuardiansTalkUnscheduleConfirmation = (type) => (
      type === 'talkUnschedule' && activeType === 'talkUnschedule'
   );
   ItineraryErrorTypes.requiresGuardiansTalkWithoutAnimalConfirmation = (type) => (
      type === 'talkWithout' && activeType === 'talkWithout'
   );
   ItineraryErrorTypes.requiresAttractionWithoutAnimalConfirmation = (type) => (
      type === 'attractionWithout' && activeType === 'attractionWithout'
   );
   ItineraryErrorTypes.requiresFixedTimeItemLongWaitConfirmation = (type) => (
      type === 'longWait' && activeType === 'longWait'
   );
   ItineraryErrorTypes.requiresWildEncounterUnscheduleConfirmation = (type) => (
      type === 'wildUnschedule' && activeType === 'wildUnschedule'
   );
   ItineraryErrorTypes.requiresShortVisitConfirmation = (type) => (
      type === 'shortVisit' && activeType === 'shortVisit'
   );
   ItineraryErrorTypes.requiresEarlyAdmissionConfirmation = (type) => (
      type === 'earlyAdmission' && activeType === 'earlyAdmission'
   );
   ItineraryErrorTypes.requiresVisitWindowOverflowConfirmation = (type) => (
      type === 'overflow' && activeType === 'overflow'
   );
   ItineraryBuildWarningsFragment.hasMultipleItineraryBuildWarnings = (issues) => (
      activeType === 'multiWarnings' && Boolean(issues?.length)
   );

   return () => {
      ItineraryErrorTypes.isItinerarySuccess = originals.success;
      ItineraryErrorTypes.requiresGuardiansTalkWildEncounterTimeConflictConfirmation = originals.conflict;
      ItineraryErrorTypes.requiresGuardiansTalkUnscheduleConfirmation = originals.unschedule;
      ItineraryErrorTypes.requiresGuardiansTalkWithoutAnimalConfirmation = originals.talkWithout;
      ItineraryErrorTypes.requiresAttractionWithoutAnimalConfirmation = originals.attractionWithout;
      ItineraryErrorTypes.requiresFixedTimeItemLongWaitConfirmation = originals.longWait;
      ItineraryErrorTypes.requiresWildEncounterUnscheduleConfirmation = originals.wildUnschedule;
      ItineraryErrorTypes.requiresShortVisitConfirmation = originals.shortVisit;
      ItineraryErrorTypes.requiresEarlyAdmissionConfirmation = originals.earlyAdmission;
      ItineraryErrorTypes.requiresVisitWindowOverflowConfirmation = originals.overflow;
      ItineraryBuildWarningsFragment.hasMultipleItineraryBuildWarnings = originals.multiWarnings;
   };
}

async function _assertConfirmationFlagPath({
   activeType,
   errorType,
   fragment,
   showMethod,
   expectedFlag,
}) {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const originalShow = fragment[showMethod];
   const restore = _stubErrorTypeChecks(activeType);
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation;
   const payloads = [];
   const date = DATE_2026_06_15;

   ItineraryClient.setItineraryRequest = async () => ({
      errorType,
      issues: [{ type: errorType }],
   });
   fragment[showMethod] = () => {};
   ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = async (options) => {
      payloads.push(options.buildConfirmedPayload());
      return { result: { errorType: 'success' }, diffBaseline: options.diffBaseline };
   };

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      fragment[showMethod] = originalShow;
      ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = originalConfirm;
      restore();
   });

   await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations({ date });

   assert.equal(payloads[Position.FIRST][expectedFlag], true);
}


test('Test_CreateConfirmedSetItineraryResult_TestArgs_ExpectWrapped', () => {
   const result = { ok: true };
   const date = DATE_2026_06_15;
   const diffBaseline = { date };

   const confirmed = ItineraryServiceSaveConfirmer.createConfirmedSetItineraryResult(
      result,
      diffBaseline
   );

   assert.equal(confirmed.result, result);
   assert.equal(confirmed.diffBaseline, diffBaseline);
});


test('Test_RequestSetItineraryConfirmation_TestConfirm_ExpectConfirmedResult', async () => {
   const originalRequest = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalCancelled = ItineraryConfirmationResult.createItineraryConfirmationCancelledResult;
   const date = DATE_2026_06_15;
   const confirmedPayload = { date, confirmed: true };
   const diffBaseline = { base: true };
   const beforeConfirmCalls = [];
   let confirmHandler = null;
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async (payload, baseline) => ({
      result: { confirmed: true, payload },
      diffBaseline: baseline,
   });
   ItineraryConfirmationResult.createItineraryConfirmationCancelledResult = ({ issues }) => ({
      cancelled: true,
      issues,
   });

   using cleanup = deferCleanup(() => {
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalRequest;
      ItineraryConfirmationResult.createItineraryConfirmationCancelledResult = originalCancelled;
   });

   const confirmedPromise = ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation({
      showConfirmation: ({ onConfirm }) => {
         confirmHandler = onConfirm;
      },
      initialResult: { issues: ['a'] },
      diffBaseline,
      buildConfirmedPayload: () => confirmedPayload,
      beforeConfirm: async (...args) => {
         beforeConfirmCalls.push(args);
      },
   });
   const doNotShowAgain = true;
   await confirmHandler({ doNotShowAgain });
   const confirmed = await confirmedPromise;

   assert.equal(beforeConfirmCalls.length, 1);
   assert.deepEqual(beforeConfirmCalls[Position.FIRST], [{ doNotShowAgain }]);
   assert.equal(confirmed.result.confirmed, true);
   assert.deepEqual(confirmed.result.payload, confirmedPayload);
   assert.equal(confirmed.diffBaseline, diffBaseline);
});


test('Test_RequestSetItineraryConfirmation_TestCancel_ExpectCancelledResult', async () => {
   const originalRequest = ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations;
   const originalCancelled = ItineraryConfirmationResult.createItineraryConfirmationCancelledResult;
   const issues = ['b'];
   const cancelledResult = { cancelled: true, issues };
   let cancelHandler = null;
   ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = async (payload, baseline) => ({
      result: { confirmed: true, payload },
      diffBaseline: baseline,
   });
   ItineraryConfirmationResult.createItineraryConfirmationCancelledResult = ({ issues: nextIssues }) => ({
      cancelled: true,
      issues: nextIssues,
   });

   using cleanup = deferCleanup(() => {
      ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations = originalRequest;
      ItineraryConfirmationResult.createItineraryConfirmationCancelledResult = originalCancelled;
   });

   const cancelledPromise = ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation({
      showConfirmation: ({ onCancel }) => {
         cancelHandler = onCancel;
      },
      initialResult: { issues },
      diffBaseline: null,
      buildConfirmedPayload: () => ({}),
   });
   cancelHandler();
   const cancelled = await cancelledPromise;

   assert.deepEqual(cancelled, cancelledResult);
});


test('Test_RequestSetItineraryWithConfirmations_TestSuccess_ExpectConfirmed', async () => {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const restore = _stubErrorTypeChecks(null);
   const date = DATE_2026_06_15;
   const diffBaseline = 'base';
   const apiResult = { errorType: 'success', itinerary: {} };
   ItineraryClient.setItineraryRequest = async () => apiResult;

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      restore();
   });

   const confirmed = await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations(
      { date },
      diffBaseline
   );

   assert.equal(confirmed.result, apiResult);
   assert.equal(confirmed.diffBaseline, diffBaseline);
});


test('Test_RequestSetItineraryWithConfirmations_TestConflictPath_ExpectConfirmation', async () => {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const originalShow = ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation;
   const originalApply = WildEncounterConflictResolver.applyConflictSelectionToItineraryDraft;
   const restore = _stubErrorTypeChecks('conflict');
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation;
   const date = DATE_2026_06_15;
   let shown = null;
   let confirmCalls = 0;
   ItineraryClient.setItineraryRequest = async (payload) => {
      if (payload.overridingConflictingGuardiansTalks) {
         return { errorType: 'success', itinerary: { date } };
      }
      return {
         errorType: 'conflict',
         issues: [{ type: 'conflict' }],
         itinerary: { animals: [], attractions: [] },
      };
   };
   ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation = (args) => {
      shown = args;
      void args.onConfirm([{ selected: true }]);
   };
   WildEncounterConflictResolver.applyConflictSelectionToItineraryDraft = () => ({
      guardiansTalks: [{ name: 'Talk' }],
      wildEncounters: [{ name: 'Encounter' }],
   });
   ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = async (options) => {
      confirmCalls += 1;
      options.showConfirmation({
         issues: options.initialResult.issues,
         onConfirm: async (...args) => {
            const payload = options.buildConfirmedPayload(...args);
            assert.equal(payload.overridingConflictingGuardiansTalks, true);
            return options.getConfirmedDiffBaseline(payload);
         },
         onCancel: () => {},
      });
      return { result: { errorType: 'success' }, diffBaseline: null };
   };

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation = originalShow;
      WildEncounterConflictResolver.applyConflictSelectionToItineraryDraft = originalApply;
      ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = originalConfirm;
      restore();
   });

   const result = await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations({
      guardiansTalks: [],
      wildEncounters: [],
   });

   assert.equal(confirmCalls, 1);
   assert.equal(result.result.errorType, 'success');
   assert.ok(shown);
});


test('Test_RequestSetItineraryWithConfirmations_TestConflictResolved_ExpectSubmittedAnimalsAndAttractionsKept', async () => {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const originalShow = ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation;
   const restore = _stubErrorTypeChecks('conflict');
   const animals = [{ species: 'Lion' }, { species: 'Tiger' }];
   const attractions = ['Greenhouse'];
   const transportations = [{ name: 'Zoomobile' }];
   const requests = [];
   ItineraryClient.setItineraryRequest = async (payload) => {
      requests.push(payload);
      if (payload.overridingConflictingGuardiansTalks) {
         return { errorType: 'success', itinerary: {} };
      }
      return {
         errorType: 'conflict',
         issues: [{ items: [{ name: 'Talk' }, { name: 'Encounter' }] }],
         itinerary: { animals: [], attractions: [], transportations: [] },
      };
   };
   ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation = ({ onConfirm }) => {
      void onConfirm([{ name: 'Encounter' }]);
   };

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      ScheduleTimeConflictFragment.showScheduleTimeConflictConfirmation = originalShow;
      restore();
   });

   const result = await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations({
      animals,
      attractions,
      transportations,
      guardiansTalks: [{ name: 'Talk' }],
      wildEncounters: ['Encounter'],
   });

   assert.equal(requests.length, 2);
   assert.deepEqual(requests[Position.SECOND].animals, animals);
   assert.deepEqual(requests[Position.SECOND].attractions, attractions);
   assert.deepEqual(requests[Position.SECOND].transportations, transportations);
   assert.deepEqual(requests[Position.SECOND].guardiansTalks, []);
   assert.deepEqual(requests[Position.SECOND].wildEncounters, ['Encounter']);
   assert.equal(result.result.errorType, 'success');
});


test('Test_RequestSetItineraryWithConfirmations_TestTalkUnschedule_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'talkUnschedule',
      errorType: 'talkUnschedule',
      fragment: GuardiansTalkUnscheduleFragment,
      showMethod: 'showGuardiansTalkUnscheduleConfirmation',
      expectedFlag: 'confirmingGuardiansTalkUnschedule',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestTalkWithoutAnimal_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'talkWithout',
      errorType: 'talkWithout',
      fragment: GuardiansTalkWithoutAnimalFragment,
      showMethod: 'showGuardiansTalkWithoutAnimalConfirmation',
      expectedFlag: 'confirmingGuardiansTalkWithoutAnimal',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestAttractionWithoutAnimal_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'attractionWithout',
      errorType: 'attractionWithout',
      fragment: AttractionWithoutAnimalFragment,
      showMethod: 'showAttractionWithoutAnimalConfirmation',
      expectedFlag: 'confirmingAttractionWithoutAnimal',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestLongWait_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'longWait',
      errorType: 'longWait',
      fragment: FixedTimeItemLongWaitFragment,
      showMethod: 'showFixedTimeItemLongWaitConfirmation',
      expectedFlag: 'confirmingFixedTimeItemLongWait',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestWildUnschedule_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'wildUnschedule',
      errorType: 'wildUnschedule',
      fragment: WildEncounterUnscheduleFragment,
      showMethod: 'showWildEncounterUnscheduleConfirmation',
      expectedFlag: 'confirmingWildEncounterUnschedule',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestEarlyAdmission_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'earlyAdmission',
      errorType: 'earlyAdmission',
      fragment: EarlyAdmissionFragment,
      showMethod: 'showEarlyAdmissionConfirmation',
      expectedFlag: 'confirmingEarlyAdmission',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestOverflow_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'overflow',
      errorType: 'overflow',
      fragment: VisitWindowOverflowFragment,
      showMethod: 'showVisitWindowOverflowConfirmation',
      expectedFlag: 'confirmingVisitWindowOverflow',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestShortVisit_ExpectFlag', async () => {
   await _assertConfirmationFlagPath({
      activeType: 'shortVisit',
      errorType: 'shortVisit',
      fragment: ShortVisitFragment,
      showMethod: 'showShortVisitConfirmation',
      expectedFlag: 'confirmingShortVisit',
   });
});


test('Test_RequestSetItineraryWithConfirmations_TestMultiWarnings_ExpectMergedOptions', async () => {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const originalShow = ItineraryBuildWarningsFragment.showItineraryBuildWarningsConfirmation;
   const originalBuild = ItineraryBuildWarningsFragment.buildConfirmedOptionsFromBuildWarnings;
   const restore = _stubErrorTypeChecks('multiWarnings');
   const originalConfirm = ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation;
   const date = DATE_2026_06_15;
   const confirmingGuardiansTalkUnschedule = true;
   const confirmingFixedTimeItemLongWait = true;
   let payload = null;
   ItineraryClient.setItineraryRequest = async () => ({
      errorType: 'other',
      issues: [{ type: 'a' }, { type: 'b' }],
   });
   ItineraryBuildWarningsFragment.showItineraryBuildWarningsConfirmation = () => {};
   ItineraryBuildWarningsFragment.buildConfirmedOptionsFromBuildWarnings = () => ({
      confirmingGuardiansTalkUnschedule,
      confirmingFixedTimeItemLongWait,
   });
   ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = async (options) => {
      payload = options.buildConfirmedPayload();
      return { result: { errorType: 'success' }, diffBaseline: null };
   };

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      ItineraryBuildWarningsFragment.showItineraryBuildWarningsConfirmation = originalShow;
      ItineraryBuildWarningsFragment.buildConfirmedOptionsFromBuildWarnings = originalBuild;
      ItineraryServiceSaveConfirmer.requestSetItineraryConfirmation = originalConfirm;
      restore();
   });

   await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations({ date });

   assert.equal(payload.confirmingGuardiansTalkUnschedule, confirmingGuardiansTalkUnschedule);
   assert.equal(payload.confirmingFixedTimeItemLongWait, confirmingFixedTimeItemLongWait);
});


test('Test_RequestSetItineraryWithConfirmations_TestUnhandledError_ExpectPassthrough', async () => {
   const originalRequest = ItineraryClient.setItineraryRequest;
   const restore = _stubErrorTypeChecks(null);
   const date = DATE_2026_06_15;
   const diffBaseline = 'base';
   const apiResult = { errorType: 'unknown', issues: [] };
   ItineraryClient.setItineraryRequest = async () => apiResult;

   using cleanup = deferCleanup(() => {
      ItineraryClient.setItineraryRequest = originalRequest;
      restore();
   });

   const confirmed = await ItineraryServiceSaveConfirmer.requestSetItineraryWithConfirmations(
      { date },
      diffBaseline
   );

   assert.equal(confirmed.result, apiResult);
   assert.equal(confirmed.diffBaseline, diffBaseline);
});
