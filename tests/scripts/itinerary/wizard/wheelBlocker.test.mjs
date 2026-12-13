import assert from 'node:assert/strict';
import test from 'node:test';

import { WheelBlocker } from '../../../../scripts/itinerary/wizard/wheelBlocker.js';
import { WheelBlockerHelper } from '../../../../scripts/itinerary/wizard/wheelBlockerHelper.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_BlockMapWheelWhileWizardOpen_TestMissingMount_ExpectNoOp', () => {
   const mountEl = null;

   assert.doesNotThrow(() => {
      WheelBlocker.blockMapWheelWhileWizardOpen(mountEl);
   });
});


test('Test_BlockMapWheelWhileWizardOpen_TestOverlayWheel_ExpectStopped', () => {
   const mountEl = document.createElement('div');
   const overlay = document.createElement('div');
   overlay.className = 'itin-overlay';
   const target = document.createElement('div');
   overlay.appendChild(target);
   mountEl.appendChild(overlay);
   const originalFind = WheelBlockerHelper.findScrollableAncestor;
   WheelBlockerHelper.findScrollableAncestor = () => null;
   const prevented = [];
   const stopped = [];

   using cleanup = deferCleanup(() => {
      WheelBlockerHelper.findScrollableAncestor = originalFind;
   });

   WheelBlocker.blockMapWheelWhileWizardOpen(mountEl);
   mountEl.listeners.wheel({
      target,
      preventDefault: () => { prevented.push(true); },
      stopPropagation: () => { stopped.push(true); },
   });

   assert.deepEqual(prevented, [true]);
   assert.deepEqual(stopped, [true]);
});


test('Test_BlockMapWheelWhileWizardOpen_TestScrollableTarget_ExpectPropagationStopped', () => {
   const mountEl = document.createElement('div');
   const overlay = document.createElement('div');
   overlay.className = 'itin-overlay';
   const target = document.createElement('div');
   overlay.appendChild(target);
   mountEl.appendChild(overlay);
   const originalFind = WheelBlockerHelper.findScrollableAncestor;
   WheelBlockerHelper.findScrollableAncestor = () => target;
   const prevented = [];
   const stopped = [];

   using cleanup = deferCleanup(() => {
      WheelBlockerHelper.findScrollableAncestor = originalFind;
   });

   WheelBlocker.blockMapWheelWhileWizardOpen(mountEl);
   mountEl.listeners.wheel({
      target,
      preventDefault: () => { prevented.push(true); },
      stopPropagation: () => { stopped.push(true); },
   });

   assert.deepEqual(prevented, []);
   assert.deepEqual(stopped, [true]);
});


test('Test_BlockMapWheelWhileWizardOpen_TestOverlayScrollable_ExpectNotPrevented', () => {
   const mountEl = document.createElement('div');
   const overlay = document.createElement('div');
   overlay.className = 'itin-overlay';
   overlay.scrollHeight = 900;
   overlay.clientHeight = 250;
   const target = document.createElement('div');
   overlay.appendChild(target);
   mountEl.appendChild(overlay);
   const original = window.getComputedStyle;
   window.getComputedStyle = (element) => ({
      overflowY: element === overlay ? 'auto' : 'visible',
   });
   globalThis.getComputedStyle = window.getComputedStyle;
   const prevented = [];
   const stopped = [];

   using cleanup = deferCleanup(() => {
      window.getComputedStyle = original;
      globalThis.getComputedStyle = original;
   });

   WheelBlocker.blockMapWheelWhileWizardOpen(mountEl);
   mountEl.listeners.wheel({
      target,
      preventDefault: () => { prevented.push(true); },
      stopPropagation: () => { stopped.push(true); },
   });

   assert.deepEqual(prevented, []);
   assert.deepEqual(stopped, [true]);
});
