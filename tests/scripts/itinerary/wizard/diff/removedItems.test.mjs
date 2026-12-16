import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { RemovedItems } from '../../../../../scripts/itinerary/wizard/diff/removedItems.js';

const LION_TALK = TestPlaces.talks.LION_TALK;

test('Test_FindRemovedItemsByField_TestMissingFromValidated_ExpectRemoved', () => {
   const carousel = { name: TestPlaces.attractions.CONSERVATION_CAROUSEL };
   const zoomobile = { name: TestPlaces.transportation.ZOOMMOBILE };
   const blank = { name: '' };
   const field = 'name';
   const previousItems = [carousel, zoomobile, blank];
   const validatedItems = [carousel];

   const removed = RemovedItems.findRemovedItemsByField(
      previousItems,
      validatedItems,
      field
   );

   assert.deepEqual(removed, [zoomobile]);
});


test('Test_MergeRemovedItems_TestBackendOnly_ExpectBackend', () => {
   const backend = [{ name: LION_TALK, removalReason: 'unavailable' }];
   const inferred = [];
   const validated = [{ name: LION_TALK }];
   const field = 'name';

   const merged = RemovedItems.mergeRemovedItems(backend, inferred, validated, field);

   assert.deepEqual(merged, backend);
});


test('Test_MergeRemovedItems_TestInferredOnly_ExpectInferred', () => {
   const inferred = [{ name: TestPlaces.animals.MASAI_GIRAFFE }];
   const field = 'name';

   const merged = RemovedItems.mergeRemovedItems(null, inferred, [], field);

   assert.deepEqual(merged, inferred);
});


test('Test_MergeRemovedItems_TestBoth_ExpectDedupedUnion', () => {
   const talk = { name: LION_TALK, removalReason: 'closed' };
   const encounter = { name: 'Red Panda Encounter' };
   const inferredTalk = { name: talk.name };
   const field = 'name';

   const merged = RemovedItems.mergeRemovedItems(
      [talk],
      [inferredTalk, encounter],
      [],
      field
   );

   assert.deepEqual(merged, [talk, encounter]);
});
