import assert from 'node:assert/strict';
import test, { beforeEach } from 'node:test';

import { TestPlaces } from '../../helpers/testPlaces.mjs';
import { OfferPastItineraryClearOrRecoverer } from '../../../../scripts/itinerary/pastItinerary/offerPastItineraryClearOrRecoverer.js';
import {
   PastItineraryPromptTracker,
} from '../../../../scripts/itinerary/pastItinerary/pastItineraryPromptTracker.js';
import { makeNoonDate } from '../../helpers/visitDateMock.mjs';
import { VisitDateValidator } from '../../../../scripts/visitDates/visitDateValidator.js';

const AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA;
const DATE_2026_01_01 = VisitDateValidator.isoDateString(2026, 1, 1);
const DATE_2026_06_10 = VisitDateValidator.isoDateString(2026, 6, 10);
const DATE_2026_06_20 = VisitDateValidator.isoDateString(2026, 6, 20);
const DATE_2026_09_08 = VisitDateValidator.isoDateString(2026, 9, 8);

const tomorrow = makeNoonDate(2026, 5, 16);


beforeEach(() => {
   PastItineraryPromptTracker.setPastItineraryPromptOpen(false);
});


test('Test_OfferPastItineraryClearOrRecovery_TestNoMount_ExpectFalse', async () => {
   const itinerary = { animals: [{ species: 'Lion' }] };

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      itinerary,
   });

   assert.equal(shown, false);
});


test('Test_OfferPastItineraryClearOrRecovery_TestPromptAlreadyOpen_ExpectTrue', async () => {
   const mountEl = {};
   const itinerary = { animals: [{ species: 'Lion' }] };

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary,
      deps: {
         isPromptOpen: () => true,
      },
   });

   assert.equal(shown, true);
});


test('Test_OfferPastItineraryClearOrRecovery_TestNoContent_ExpectFalse', async () => {
   const mountEl = {};
   const itinerary = { animals: [] };

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary,
      deps: {
         isPromptOpen: () => false,
         hasContent: () => false,
      },
   });

   assert.equal(shown, false);
});


test('Test_OfferPastItineraryClearOrRecovery_TestDateStillValid_ExpectFalse', async () => {
   const mountEl = {};
   const visitDate = VisitDateValidator.isoDateString(2026, 9, 20);
   const earliestSelectableDate = DATE_2026_09_08;
   const itinerary = {
      date: visitDate,
      animals: [{ species: 'Lion' }],
   };

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary,
      deps: {
         isPromptOpen: () => false,
         hasContent: () => true,
         resolveEarliestVisitDate: async () => earliestSelectableDate,
         isVisitDateBeforeFloor: () => false,
      },
   });

   assert.equal(shown, false);
});


test('Test_OfferPastItineraryClearOrRecovery_TestClearPath_ExpectCleared', async () => {
   const events = [];
   const promptFlags = [];
   const prompt = 'prompt';
   const clear = 'clear';
   const cleared = 'cleared';
   const promptOpened = true;
   const promptClosed = false;
   const visitDate = DATE_2026_01_01;
   const earliestSelectableDate = DATE_2026_09_08;
   const animal = { species: 'Lion' };
   const mountEl = { id: 'mount' };

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary: {
         date: visitDate,
         animals: [animal],
      },
      onCleared: () => {
         events.push(cleared);
      },
      deps: {
         isPromptOpen: () => false,
         setPromptOpen: (value) => {
            promptFlags.push(value);
         },
         hasContent: () => true,
         resolveEarliestVisitDate: async () => earliestSelectableDate,
         isVisitDateBeforeFloor: () => true,
         showChoicePrompt: ({ onClear }) => {
            events.push(prompt);
            onClear();
         },
         clearItinerary: async () => {
            events.push(clear);
         },
      },
   });

   assert.equal(shown, true);
   assert.deepEqual(promptFlags, [promptOpened, promptClosed]);
   assert.deepEqual(events, [prompt, clear, cleared]);
});


test('Test_OfferPastItineraryClearOrRecovery_TestRecoverPath_ExpectRecovered', async () => {
   const events = [];
   const promptFlags = [];
   const prompt = 'prompt';
   const recover = 'recover';
   const recovered = 'recovered';
   const promptOpened = true;
   const promptClosed = false;
   const visitDate = DATE_2026_01_01;
   const earliestSelectableDate = DATE_2026_09_08;
   const recoveredDate = VisitDateValidator.isoDateString(2026, 9, 10);
   const recoveredItinerary = { date: recoveredDate };
   const animal = { species: 'Lion' };
   const mountEl = { id: 'mount' };
   let recoverOptions;

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary: {
         date: visitDate,
         animals: [animal],
      },
      onRecovered: (itin) => {
         events.push([recovered, itin]);
      },
      deps: {
         isPromptOpen: () => false,
         setPromptOpen: (value) => {
            promptFlags.push(value);
         },
         hasContent: () => true,
         resolveEarliestVisitDate: async () => earliestSelectableDate,
         isVisitDateBeforeFloor: () => true,
         showChoicePrompt: ({ onRecover }) => {
            events.push(prompt);
            onRecover();
         },
         recoverItineraryDate: (options) => {
            recoverOptions = options;
            events.push(recover);
            options.onComplete(recoveredItinerary);
         },
      },
   });

   assert.equal(shown, true);
   assert.equal(recoverOptions.earliestSelectableDate, earliestSelectableDate);
   assert.deepEqual(promptFlags, [promptOpened, promptClosed]);
   assert.deepEqual(events, [prompt, recover, [recovered, recoveredItinerary]]);
});


test('Test_OfferPastItineraryClearOrRecovery_TestRecoverCancel_ExpectPromptAgain', async () => {
   const events = [];
   const prompt = 'prompt';
   const visitDate = DATE_2026_01_01;
   const earliestSelectableDate = DATE_2026_09_08;
   const animal = { species: 'Lion' };
   const mountEl = { id: 'mount' };
   let recoverOptions;
   let shouldRecover = true;

   const shown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      mountEl,
      itinerary: {
         date: visitDate,
         animals: [animal],
      },
      deps: {
         isPromptOpen: () => false,
         setPromptOpen: () => {},
         hasContent: () => true,
         resolveEarliestVisitDate: async () => earliestSelectableDate,
         isVisitDateBeforeFloor: () => true,
         showChoicePrompt: ({ onRecover }) => {
            events.push(prompt);
            if (shouldRecover) {
               shouldRecover = false;
               onRecover();
            }
         },
         recoverItineraryDate: (options) => {
            recoverOptions = options;
         },
      },
   });

   recoverOptions.onCancel();

   assert.equal(shown, true);
   assert.deepEqual(events, [prompt, prompt]);
});


test('Test_OfferPastItineraryClearOrRecovery_TestEmpty_ExpectNoPrompt', async () => {
   const itinerary = {
      date: '',
      animals: [],
      attractions: [],
      guardiansTalks: [],
      wildEncounters: [],
   };

   const pastDatePromptShown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      itinerary,
      mountEl: { replaceChildren() {} },
      deps: {
         isVisitDateBeforeFloor: () => true,
      },
   });

   assert.equal(pastDatePromptShown, false);
});


test('Test_OfferPastItineraryClearOrRecovery_TestPastDate_ExpectPrompt', async () => {
   const calls = [];
   const mountEl = { replaceChildren() {} };
   const date = DATE_2026_06_10;
   const recoveredDate = DATE_2026_06_20;
   const animal = { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA };
   const prompt = 'prompt';
   const recovery = 'recovery';
   const recovered = 'recovered';

   const pastDatePromptShown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      itinerary: {
         date,
         animals: [animal],
      },
      mountEl,
      onCleared: () => calls.push('cleared'),
      onRecovered: () => calls.push(recovered),
      deps: {
         isVisitDateBeforeFloor: () => true,
         resolveEarliestVisitDate: async () => tomorrow,
         showChoicePrompt: ({ onRecover }) => {
            calls.push(prompt);
            onRecover();
         },
         recoverItineraryDate: ({ onComplete }) => {
            calls.push(recovery);
            onComplete({ date: recoveredDate });
         },
         clearItinerary: async () => {
            calls.push('clear');
         },
      },
   });

   assert.equal(pastDatePromptShown, true);
   assert.deepEqual(calls, [prompt, recovery, recovered]);
});


test('Test_OfferPastItineraryClearOrRecovery_TestChooseClear_ExpectCleared', async () => {
   const calls = [];
   const mountEl = { replaceChildren() {} };
   const date = DATE_2026_06_10;
   const animal = { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA };
   const clear = 'clear';
   const cleared = 'cleared';

   const pastDatePromptShown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      itinerary: {
         date,
         animals: [animal],
      },
      mountEl,
      onCleared: () => calls.push(cleared),
      deps: {
         isVisitDateBeforeFloor: () => true,
         resolveEarliestVisitDate: async () => tomorrow,
         showChoicePrompt: ({ onClear }) => {
            onClear();
         },
         clearItinerary: async () => {
            calls.push(clear);
         },
      },
   });

   assert.equal(pastDatePromptShown, true);
   assert.deepEqual(calls, [clear, cleared]);
});


test('Test_OfferPastItineraryClearOrRecovery_TestCurrent_ExpectNoPrompt', async () => {
   const date = DATE_2026_06_20;
   const animal = { species: TestPlaces.animals.CHEETAH, exhibit: AFRICA_SAVANNA };

   const pastDatePromptShown = await OfferPastItineraryClearOrRecoverer.offerPastItineraryClearOrRecovery({
      itinerary: {
         date,
         animals: [animal],
      },
      mountEl: { replaceChildren() {} },
      deps: {
         isVisitDateBeforeFloor: () => false,
      },
   });

   assert.equal(pastDatePromptShown, false);
});
