import assert from 'node:assert/strict';
import test from 'node:test';

import { DraftStore } from '../../../scripts/itinerary/draftStore.js';
import { ItinerarySearchContextHelper } from '../../../scripts/itinerary/itinerarySearchContextHelper.js';
import { VisitDateResolver } from '../../../scripts/itinerary/visitDateResolver.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { createLocalStorageMock } from '../helpers/localStorageMock.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';


test('Test_ResolveItinerarySearchDate_TestOverride_ExpectDate', async () => {
   globalThis.localStorage = createLocalStorageMock();
   const date = VisitDateValidator.isoDateString(2026, 9, 8);

   const resolved = await ItinerarySearchContextHelper.resolveItinerarySearchDate(date);

   assert.equal(resolved, date);
});


test('Test_ResolveItinerarySearchDate_TestStored_ExpectStoredDate', async () => {
   globalThis.localStorage = createLocalStorageMock();
   const storedDate = VisitDateValidator.isoDateString(2026, 9, 9);
   DraftStore.setStoredItineraryDate(storedDate);

   const resolved = await ItinerarySearchContextHelper.resolveItinerarySearchDate('');

   assert.equal(resolved, storedDate);
});


test('Test_ResolveItinerarySearchDate_TestFallback_ExpectResolvedDate', async () => {
   globalThis.localStorage = createLocalStorageMock();
   DraftStore.setStoredItineraryDate('');
   const original = VisitDateResolver.resolveEffectiveItineraryHoursDateIso;
   const fallbackDate = VisitDateValidator.isoDateString(2026, 9, 10);
   VisitDateResolver.resolveEffectiveItineraryHoursDateIso = async () => fallbackDate;

   using cleanup = deferCleanup(() => {
      VisitDateResolver.resolveEffectiveItineraryHoursDateIso = original;
   });

   const resolved = await ItinerarySearchContextHelper.resolveItinerarySearchDate('');

   assert.equal(resolved, fallbackDate);
});
