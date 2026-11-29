import assert from 'node:assert/strict';
import { test } from 'node:test';

import { DayPlannerActionAnnouncer } from '../../../../scripts/itinerary/panel/dayPlannerActionAnnouncer.js';
import { Strings } from '../../../../scripts/strings.js';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks({
   after: () => {
      DayPlannerActionAnnouncer.liveRegion = null;
   },
});


function _findStatusRegions() {
   return document.body.children.filter((child) => child.getAttribute('role') === 'status');
}


function _installDeferredAnimationFrames(t) {
   const pendingFrames = [];
   const originalRequestAnimationFrame = globalThis.requestAnimationFrame;

   globalThis.requestAnimationFrame = (callback) => {
      pendingFrames.push(callback);
      return pendingFrames.length;
   };

   t.after(() => {
      globalThis.requestAnimationFrame = originalRequestAnimationFrame;
   });

   return {
      flush() {
         const frames = pendingFrames.splice(0, pendingFrames.length);
         frames.forEach((callback) => {
            callback();
         });
      },
   };
}


test('Test_EnsureLiveRegion_TestFirstCall_ExpectEmptyPoliteRegionInBody', () => {
   const liveRegion = DayPlannerActionAnnouncer.ensureLiveRegion();

   assert.deepEqual(_findStatusRegions(), [liveRegion]);
   assert.equal(liveRegion.getAttribute('aria-live'), 'polite');
   assert.equal(liveRegion.getAttribute('aria-atomic'), 'true');
   assert.equal(liveRegion.textContent, '');
});


test('Test_EnsureLiveRegion_TestRepeatedCalls_ExpectSameSingleRegion', () => {
   const first = DayPlannerActionAnnouncer.ensureLiveRegion();
   const second = DayPlannerActionAnnouncer.ensureLiveRegion();

   assert.equal(second, first);
   assert.equal(_findStatusRegions().length, 1);
});


test('Test_EnsureLiveRegion_TestRegionRemovedFromBody_ExpectRecreated', () => {
   const first = DayPlannerActionAnnouncer.ensureLiveRegion();
   document.body.children.splice(document.body.children.indexOf(first), 1);

   const second = DayPlannerActionAnnouncer.ensureLiveRegion();

   assert.notEqual(second, first);
   assert.deepEqual(_findStatusRegions(), [second]);
});


test('Test_Announce_TestMessage_ExpectRegionEmptyUntilFrameThenFilled', (t) => {
   const frames = _installDeferredAnimationFrames(t);
   const message = Strings.itinerary.dayPlanner.unscheduleAllSuccess;

   DayPlannerActionAnnouncer.announce(message);
   const [liveRegion] = _findStatusRegions();

   assert.equal(liveRegion.textContent, '');

   frames.flush();
   assert.equal(liveRegion.textContent, message);
});


test('Test_Announce_TestMessage_ExpectRemainsUntilNextAnnounce', (t) => {
   const frames = _installDeferredAnimationFrames(t);
   const first = Strings.itinerary.dayPlanner.rebuildScheduleSuccess;
   const second = Strings.itinerary.dayPlanner.unscheduleAllSuccess;

   DayPlannerActionAnnouncer.announce(first);
   const [liveRegion] = _findStatusRegions();
   frames.flush();

   assert.equal(liveRegion.textContent, first);

   DayPlannerActionAnnouncer.announce(second);

   assert.equal(liveRegion.textContent, '');
   frames.flush();
   assert.equal(liveRegion.textContent, second);
});


test('Test_Announce_TestSecondMessageBeforeFrame_ExpectOnlyLatestAnnounced', (t) => {
   const frames = _installDeferredAnimationFrames(t);
   const first = Strings.itinerary.dayPlanner.rebuildScheduleSuccess;
   const second = Strings.itinerary.dayPlanner.unscheduleAllSuccess;

   DayPlannerActionAnnouncer.announce(first);
   DayPlannerActionAnnouncer.announce(second);
   const [liveRegion] = _findStatusRegions();

   assert.equal(liveRegion.textContent, '');
   frames.flush();
   assert.equal(liveRegion.textContent, second);
});


test('Test_Announce_TestSameMessageTwice_ExpectClearedBeforeEachAnnouncement', (t) => {
   const frames = _installDeferredAnimationFrames(t);
   const message = Strings.itinerary.dayPlanner.unscheduleAllSuccess;

   DayPlannerActionAnnouncer.announce(message);
   const [liveRegion] = _findStatusRegions();
   frames.flush();
   assert.equal(liveRegion.textContent, message);

   DayPlannerActionAnnouncer.announce(message);

   assert.equal(liveRegion.textContent, '');
   frames.flush();
   assert.equal(liveRegion.textContent, message);
});
