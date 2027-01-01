import assert from 'node:assert/strict';
import test from 'node:test';

import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { SpeciesOverlayContentBuilder } from '../../../scripts/overlays/speciesOverlayContentBuilder.js';
import { TooltipCardElementBuilder } from '../../../scripts/tooltips/renderers/tooltipCardElementBuilder.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';
import { TestPlaces } from '../helpers/testPlaces.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const LION_IMAGE = 'lion.jpg';
const FALLBACK_IMAGE = 'fallback.jpg';
const ERROR = { type: 'error' };
const LOAD = { type: 'load' };
const HIDDEN = 'none';

installDomTestHooks();


function _installOnlineListener() {
   const listeners = new Map();
   window.addEventListener = (type, handler) => {
      listeners.set(type, handler);
   };
   window.removeEventListener = (type) => {
      listeners.delete(type);
   };

   return {
      goOnline: () => {
         listeners.get('online')?.();
      },
      cleanup: deferCleanup(() => {
         OfflineRecovery.pendingTasks.clear();
      }),
   };
}


function _trackImageLoads(image) {
   const loads = [];
   let src = image.src;
   Object.defineProperty(image, 'src', {
      configurable: true,
      get: () => src,
      set: (value) => {
         src = value;
         loads.push(value);
      },
   });
   return loads;
}


test('Test_RecoverableImage_TestPopupImageFailure_ExpectImageReloadedOnline', () => {
   const page = _installOnlineListener();
   using cleanup = page.cleanup;

   const frame = TooltipCardElementBuilder.createTooltipImageFrame({
      src: LION_IMAGE,
      alt: AFRICAN_LION,
   });
   const image = frame.querySelector('img');
   const loads = _trackImageLoads(image);
   image.dispatchEvent(LOAD);

   assert.deepEqual(loads, []);
   assert.equal(OfflineRecovery.pendingTasks.size, 0);

   image.dispatchEvent(ERROR);
   assert.equal(frame.style.display, HIDDEN);

   page.goOnline();
   assert.deepEqual(loads, [LION_IMAGE]);
   image.dispatchEvent(LOAD);
   assert.equal(frame.style.display, '');

   image.dispatchEvent(ERROR);
   assert.equal(frame.style.display, HIDDEN);
   page.goOnline();
   assert.deepEqual(loads, [LION_IMAGE, LION_IMAGE]);
   image.dispatchEvent(LOAD);
   assert.equal(frame.style.display, '');
   assert.equal(OfflineRecovery.pendingTasks.size, 0);
});


test('Test_RecoverableImage_TestSpeciesDetailImageFailure_ExpectImageReloadedOnline', () => {
   const page = _installOnlineListener();
   using cleanup = page.cleanup;

   const image = SpeciesOverlayContentBuilder.createSpeciesImage({
      species: AFRICAN_LION,
      exhibit: 'African Savanna',
   });
   const originalSrc = image.src;
   const loads = _trackImageLoads(image);

   image.dispatchEvent(ERROR);
   assert.equal(image.style.display, HIDDEN);
   assert.deepEqual(loads, []);

   page.goOnline();
   assert.deepEqual(loads, [originalSrc]);
   image.dispatchEvent(LOAD);
   assert.equal(image.style.display, '');
   assert.equal(image.alt, AFRICAN_LION);
});


test('Test_RecoverableImage_TestFallbackImageFailure_ExpectOriginalImageReloadedOnline', () => {
   const page = _installOnlineListener();
   using cleanup = page.cleanup;

   const frame = TooltipCardElementBuilder.createTooltipImageFrame({
      src: LION_IMAGE,
      alt: AFRICAN_LION,
      fallbackSrc: FALLBACK_IMAGE,
   });
   const image = frame.querySelector('img');
   const loads = _trackImageLoads(image);

   image.dispatchEvent(ERROR);
   assert.equal(image.src, FALLBACK_IMAGE);
   assert.notEqual(frame.style.display, HIDDEN);

   image.dispatchEvent(ERROR);
   assert.equal(frame.style.display, HIDDEN);

   page.goOnline();
   assert.deepEqual(loads, [FALLBACK_IMAGE, LION_IMAGE]);
   image.dispatchEvent(LOAD);
   assert.equal(frame.style.display, '');
});
