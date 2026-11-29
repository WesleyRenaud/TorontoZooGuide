import assert from 'node:assert/strict';
import test from 'node:test';

import { DayPlannerTimelineTabOrder } from '../../../../../scripts/itinerary/panel/components/dayPlannerTimelineTabOrder.js';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_ExcludeFromTabOrder_TestFocusables_ExpectTabIndexExcluded', () => {
   const timeline = document.createElement('div');
   const button = document.createElement('button');
   const link = document.createElement('span');
   const input = document.createElement('input');
   const tabbable = document.createElement('span');
   const inert = document.createElement('div');

   button.type = 'button';
   link.setAttribute('role', 'button');
   tabbable.setAttribute('tabindex', '0');
   timeline.appendChild(button);
   timeline.appendChild(link);
   timeline.appendChild(input);
   timeline.appendChild(tabbable);
   timeline.appendChild(inert);

   DayPlannerTimelineTabOrder.excludeFromTabOrder(timeline);

   assert.equal(button.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
   assert.equal(link.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
   assert.equal(input.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
   assert.equal(tabbable.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
   assert.equal(inert.getAttribute('tabindex'), null);
});


test('Test_Watch_TestExistingAndAddedFocusables_ExpectExcludedFromTabOrder', (t) => {
   const originalObserver = globalThis.MutationObserver;
   let observedTarget = null;
   let observedOptions = null;
   let recordedCallback = null;

   function FakeMutationObserver(callback) {
      recordedCallback = callback;
      this.observe = (target, options) => {
         observedTarget = target;
         observedOptions = options;
      };
   }

   globalThis.MutationObserver = FakeMutationObserver;
   t.after(() => {
      globalThis.MutationObserver = originalObserver;
   });

   const timeline = document.createElement('div');
   const existing = document.createElement('button');
   const added = document.createElement('button');

   existing.type = 'button';
   added.type = 'button';
   timeline.appendChild(existing);

   DayPlannerTimelineTabOrder.watch(timeline);

   assert.equal(existing.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
   assert.equal(observedTarget, timeline);
   assert.deepEqual(observedOptions, DayPlannerTimelineTabOrder.OBSERVER_OPTIONS);

   timeline.appendChild(added);
   recordedCallback();

   assert.equal(added.getAttribute('tabindex'), DayPlannerTimelineTabOrder.EXCLUDED_TAB_INDEX);
});
