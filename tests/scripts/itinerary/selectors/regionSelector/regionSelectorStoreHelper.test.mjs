import assert from 'node:assert/strict';
import test from 'node:test';

import { RegionSelectorStoreHelper } from '../../../../../scripts/itinerary/selectors/regionSelector/regionSelectorStoreHelper.js';
import { ItinerarySearchContext } from '../../../../../scripts/itinerary/itinerarySearchContext.js';
import { SearchContext } from '../../../../../scripts/search/searchContext.js';
import { VisitDateValidator } from '../../../../../scripts/visitDates/visitDateValidator.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';


test('Test_ResolveAnimalsByExhibitQueryContext_TestExistingDate_ExpectSameContext', async () => {
   const original = ItinerarySearchContext.getItineraryDateSearchContext;
   const existingContext = {
      month: 'JUN',
      day: 15,
   };
   ItinerarySearchContext.getItineraryDateSearchContext = async () => existingContext;

   using cleanup = deferCleanup(() => {
      ItinerarySearchContext.getItineraryDateSearchContext = original;
   });

   const context = await RegionSelectorStoreHelper.resolveAnimalsByExhibitQueryContext();

   assert.deepEqual(context, existingContext);
});


test('Test_ResolveAnimalsByExhibitQueryContext_TestMissingDate_ExpectBuiltContext', async () => {
   const originalItinerary = ItinerarySearchContext.getItineraryDateSearchContext;
   const originalSearch = SearchContext.buildDateSearchContext;
   const originalToday = VisitDateValidator.getToday;
   const originalIso = VisitDateValidator.toISODate;
   const isoDate = VisitDateValidator.isoDateString(2026, 6, 15);
   const month = 'JUN';
   const day = 15;
   ItinerarySearchContext.getItineraryDateSearchContext = async () => ({ month: null, day: null });
   VisitDateValidator.getToday = () => new Date(2026, 5, day, 12);
   VisitDateValidator.toISODate = () => isoDate;
   SearchContext.buildDateSearchContext = async (value) => ({
      month,
      day,
      isoDate: value,
   });

   using cleanup = deferCleanup(() => {
      ItinerarySearchContext.getItineraryDateSearchContext = originalItinerary;
      SearchContext.buildDateSearchContext = originalSearch;
      VisitDateValidator.getToday = originalToday;
      VisitDateValidator.toISODate = originalIso;
   });

   const context = await RegionSelectorStoreHelper.resolveAnimalsByExhibitQueryContext();

   assert.equal(context.month, month);
   assert.equal(context.day, day);
   assert.equal(context.isoDate, isoDate);
});
