import assert from 'node:assert/strict';
import test from 'node:test';

import { RectOverlap } from '../../../scripts/shared/rectOverlap.js';


const BASE = { left: 10, top: 10, right: 30, bottom: 30 };


test('Test_Overlaps_TestIntersectingRects_ExpectTrue', () => {
   const intersecting = [
      { left: 20, top: 20, right: 40, bottom: 40 },
      { left: 0, top: 0, right: 50, bottom: 50 },
      { left: 15, top: 15, right: 25, bottom: 25 },
      BASE,
   ];

   for (const rect of intersecting) {
      assert.equal(RectOverlap.overlaps(BASE, rect), true);
      assert.equal(RectOverlap.overlaps(rect, BASE), true);
   }
});


test('Test_Overlaps_TestSeparatedRects_ExpectFalse', () => {
   const separated = [
      { left: 0, top: 10, right: 5, bottom: 30 },
      { left: 35, top: 10, right: 40, bottom: 30 },
      { left: 10, top: 0, right: 30, bottom: 5 },
      { left: 10, top: 35, right: 30, bottom: 40 },
   ];

   for (const rect of separated) {
      assert.equal(RectOverlap.overlaps(BASE, rect), false);
   }
});


test('Test_Overlaps_TestTouchingEdges_ExpectFalse', () => {
   const touching = [
      { left: 0, top: 10, right: 10, bottom: 30 },
      { left: 30, top: 10, right: 40, bottom: 30 },
      { left: 10, top: 0, right: 30, bottom: 10 },
      { left: 10, top: 30, right: 30, bottom: 40 },
   ];

   for (const rect of touching) {
      assert.equal(RectOverlap.overlaps(BASE, rect), false);
   }
});
