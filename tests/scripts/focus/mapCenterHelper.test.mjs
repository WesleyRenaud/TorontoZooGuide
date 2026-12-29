import assert from 'node:assert/strict';
import test from 'node:test';

import { MapCenterHelper } from '../../../scripts/focus/mapCenterHelper.js';
import { AppConfig } from '../../../scripts/config/appConfig.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _makeFocusFixture({ markerRect, tooltipRect, mapRect, viewportRect = mapRect }) {
   const pans = [];
   const panzoom = {
      options: { contain: AppConfig.DEFAULT_MAP_CONTAIN },
      getScale: () => 1,
      getPan: () => ({ x: 0, y: 0 }),
      setOptions({ contain }) { this.options.contain = contain; },
      pan(x, y) { pans.push({ x, y }); },
   };
   const tooltipEl = { getBoundingClientRect: () => ({ ...tooltipRect, width: tooltipRect.right - tooltipRect.left, height: tooltipRect.bottom - tooltipRect.top }) };
   const marker = {
      getBoundingClientRect: () => ({ ...markerRect, width: markerRect.right - markerRect.left, height: markerRect.bottom - markerRect.top }),
   };
   const viewportEl = { getBoundingClientRect: () => viewportRect };
   const mapInner = { getBoundingClientRect: () => mapRect };

   return { panzoom, marker, viewportEl, tooltipEl, mapInner, pans };
}

const MAP = { left: 0, top: 0, right: 400, bottom: 540, width: 400, height: 540 };


test('Test_UncoverMarker_TestPopupClearOfMarker_ExpectNoPan', () => {
   const clearRects = [
      { left: 220, top: 100, right: 390, bottom: 500 },
      { left: 10, top: 100, right: 180, bottom: 500 },
      { left: 40, top: 10, right: 360, bottom: 250 },
      { left: 40, top: 290, right: 360, bottom: 530 },
   ];

   for (const tooltipRect of clearRects) {
      const f = _makeFocusFixture({
         markerRect: { left: 190, top: 260, right: 210, bottom: 280 },
         tooltipRect,
         mapRect: MAP,
      });

      MapCenterHelper.uncoverMarker(f.panzoom, f.marker, f.viewportEl, f.tooltipEl, f.mapInner);

      assert.equal(f.pans.length, 0);
   }
});


test('Test_UncoverMarker_TestTallPopupAndRoomBelow_ExpectMarkerMovedAbovePopup', () => {
   const f = _makeFocusFixture({
      markerRect: { left: 190, top: 260, right: 210, bottom: 280 },
      tooltipRect: { left: 40, top: 130, right: 360, bottom: 520 },
      mapRect: MAP,
   });

   MapCenterHelper.uncoverMarker(f.panzoom, f.marker, f.viewportEl, f.tooltipEl, f.mapInner);

   assert.ok(f.pans.length > 0);
   assert.equal(f.pans[0].x, 0);
   assert.equal(f.pans[0].y, 126 - 280);
});


test('Test_UncoverMarker_TestPopupTallerThanMap_ExpectMarkerMovedToRightEdge', () => {
   const shortMap = { left: 0, top: 0, right: 450, bottom: 290, width: 450, height: 290 };
   const f = _makeFocusFixture({
      markerRect: { left: 220, top: 140, right: 228, bottom: 148 },
      tooltipRect: { left: 66, top: 12, right: 384, bottom: 383 },
      mapRect: shortMap,
   });

   MapCenterHelper.uncoverMarker(f.panzoom, f.marker, f.viewportEl, f.tooltipEl, f.mapInner);

   assert.equal(f.pans[0].x, 450 - 12 - 228 + 1);
   assert.equal(f.pans[0].y, 1);
});


test('Test_UncoverMarker_TestNoRoomAnywhere_ExpectNoPan', () => {
   const tinyMap = { left: 0, top: 0, right: 300, bottom: 290, width: 300, height: 290 };
   const f = _makeFocusFixture({
      markerRect: { left: 145, top: 140, right: 153, bottom: 148 },
      tooltipRect: { left: 0, top: 12, right: 290, bottom: 383 },
      mapRect: tinyMap,
   });

   MapCenterHelper.uncoverMarker(f.panzoom, f.marker, f.viewportEl, f.tooltipEl, f.mapInner);

   assert.equal(f.pans.length, 0);
});


test('Test_UncoverMarker_TestContainerTallerThanMap_ExpectMapBoundsUsed', () => {
   const calls = [];
   const original = MapCenterHelper.centerMarkerWithContain;
   MapCenterHelper.centerMarkerWithContain = (...args) => { calls.push(args); };

   using cleanup = deferCleanup(() => {
      MapCenterHelper.centerMarkerWithContain = original;
   });

   const map = { left: 0, top: 200, right: 450, bottom: 700, width: 450, height: 500 };
   const container = { left: 0, top: 0, right: 450, bottom: 700, width: 450, height: 700 };
   const f = _makeFocusFixture({
      markerRect: { left: 220, top: 440, right: 240, bottom: 460 },
      tooltipRect: { left: 66, top: 212, right: 384, bottom: 687 },
      mapRect: map,
      viewportRect: container,
   });

   MapCenterHelper.uncoverMarker(f.panzoom, f.marker, f.viewportEl, f.tooltipEl, f.mapInner);

   assert.deepEqual(calls, [[f.panzoom, f.marker, f.viewportEl, 450 - 12 - 240, 0]]);
});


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


test('Test_CenterMarkerWithContain_TestZoomedPage_ExpectMarkerCentred', ({ mock }) => {
   mock.method(globalThis, 'getComputedStyle', () => ({ zoom: '2' }));
   const f = _makeFocusFixture({
      markerRect: { left: 200, top: 300, right: 240, bottom: 340 },
      tooltipRect: { left: 0, top: 0, right: 10, bottom: 10 },
      mapRect: { left: 0, top: 0, right: 800, bottom: 1080, width: 800, height: 1080 },
   });
   f.viewportEl.closest = () => ({});

   MapCenterHelper.centerMarkerWithContain(f.panzoom, f.marker, f.viewportEl);

   assert.deepEqual(f.pans[0], { x: 90, y: 110 });
});
