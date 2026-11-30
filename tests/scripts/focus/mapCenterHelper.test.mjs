import assert from 'node:assert/strict';
import test from 'node:test';

import { MapCenterHelper } from '../../../scripts/focus/mapCenterHelper.js';
import { AppConfig } from '../../../scripts/config/appConfig.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_CenterMarkerWithContain_TestPanzoom_ExpectPannedAndRestored', () => {
   const pans = [];
   const contains = [];
   const contain = AppConfig.DEFAULT_MAP_CONTAIN;
   const panzoom = {
      options: { contain },
      getScale: () => 2,
      getPan: () => ({ x: 0, y: 0 }),
      setOptions({ contain: next }) { contains.push(next); this.options.contain = next; },
      pan(x, y, options) { pans.push({ x, y, options }); },
   };
   const markerEl = {
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 10, height: 10 }),
   };
   const viewportEl = {
      getBoundingClientRect: () => ({ left: 0, top: 0, width: 100, height: 100 }),
   };

   MapCenterHelper.centerMarkerWithContain(panzoom, markerEl, viewportEl);

   assert.ok(pans.length >= 2);
   assert.equal(panzoom.options.contain, contain);
   assert.ok(contains.includes('none'));
});


test('Test_CenterMarkerWithContain_TestMissingArgs_ExpectNoThrow', () => {
   const panzoom = null;
   const markerEl = null;
   const viewportEl = null;

   const center = () => MapCenterHelper.centerMarkerWithContain(panzoom, markerEl, viewportEl);

   assert.doesNotThrow(center);
});


test('Test_RevealMarker_TestOutsideViewport_ExpectMinimalPanWithoutZoom', ({ mock }) => {
   mock.method(globalThis, 'getComputedStyle', () => ({ outlineWidth: '2px', outlineOffset: '2px' }));
   const panzoom = { getScale: () => 2, getPan: () => ({ x: 10, y: 30 }), pan: mock.fn() };
   const viewport = {
      clientWidth: 100,
      getBoundingClientRect: () => ({ left: 0, right: 100, top: 0, bottom: 100, width: 100 }),
   };
   const marker = { getBoundingClientRect: () => ({ left: 80, right: 95, top: 30, bottom: 50 }) };

   MapCenterHelper.revealMarker(panzoom, marker, viewport);

   assert.deepEqual(panzoom.pan.mock.calls[0].arguments, [7.5, 30, { animate: false }]);
});
