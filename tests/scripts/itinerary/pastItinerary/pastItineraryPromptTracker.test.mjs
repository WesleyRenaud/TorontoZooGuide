import assert from 'node:assert/strict';
import test from 'node:test';

import { PastItineraryPromptTracker } from '../../../../scripts/itinerary/pastItinerary/pastItineraryPromptTracker.js';


test('Test_SetPastItineraryPromptOpen_TestTrue_ExpectOpen', () => {
   PastItineraryPromptTracker.setPastItineraryPromptOpen(false);
   const isOpen = true;

   PastItineraryPromptTracker.setPastItineraryPromptOpen(isOpen);
   const isOpenAfterSet = PastItineraryPromptTracker.isPastItineraryPromptOpen();

   assert.equal(isOpenAfterSet, isOpen);
});


test('Test_SetPastItineraryPromptOpen_TestFalseAfterOpen_ExpectClosed', () => {
   PastItineraryPromptTracker.setPastItineraryPromptOpen(true);

   PastItineraryPromptTracker.setPastItineraryPromptOpen(false);
   const isOpen = PastItineraryPromptTracker.isPastItineraryPromptOpen();

   assert.equal(isOpen, false);
});
