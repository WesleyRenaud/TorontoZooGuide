import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryClient } from '../../../scripts/api/itineraryClient.js';
import { DraftStore } from '../../../scripts/itinerary/draftStore.js';
import { ItineraryServiceHelper } from '../../../scripts/itinerary/itineraryServiceHelper.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { createLocalStorageMock } from '../helpers/localStorageMock.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';


test('Test_FetchSavedItineraryVisitDate_TestResponse_ExpectStored', async () => {
   globalThis.localStorage = createLocalStorageMock();
   const original = ItineraryClient.getItineraryDateRequest;
   const date = VisitDateValidator.isoDateString(2026, 9, 8);
   ItineraryClient.getItineraryDateRequest = async () => ({ date });

   using cleanup = deferCleanup(() => {
      ItineraryClient.getItineraryDateRequest = original;
   });

   const fetched = await ItineraryServiceHelper.fetchSavedItineraryVisitDate();

   assert.equal(fetched, date);
   assert.equal(DraftStore.getStoredItineraryDate(), date);
});
