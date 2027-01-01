import assert from 'node:assert/strict';
import test from 'node:test';

import { MapStageController } from '../../../scripts/map/mapStageController.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const MAP_WIDTH_PX = 4096;
const MAP_HEIGHT_PX = 2665;
const WIDE_CONTAINER_WIDTH = 2000;
const WIDE_CONTAINER_HEIGHT = 800;
const NARROW_CONTAINER_WIDTH = 800;
const NARROW_CONTAINER_HEIGHT = 1200;


function _contentAspect() {
   return MAP_WIDTH_PX / MAP_HEIGHT_PX;
}


function _mountZooMap() {
   const mount = document.createElement('div');
   const svg = document.createElement('svg');

   mount.id = 'zooMapMount';
   svg.setAttribute('viewBox', `0 0 ${MAP_WIDTH_PX} ${MAP_HEIGHT_PX}`);
   mount.appendChild(svg);
   document.body.appendChild(mount);
   document.getElementById = (id) => (id === mount.id ? mount : null);
}


function _stageBox(mapInner) {
   mapInner.clientWidth = WIDE_CONTAINER_WIDTH;
   mapInner.clientHeight = WIDE_CONTAINER_HEIGHT;
   return mapInner;
}


function _withReferenceFrame(mapInner, run, { properties = {}, probe = null } = {}) {
   const originalGetComputedStyle = globalThis.getComputedStyle;
   const originalCreateElement = document.createElement.bind(document);

   document.documentElement = originalCreateElement('html');
   window.innerWidth = 1920;
   globalThis.getComputedStyle = () => ({
      getPropertyValue(property) {
         return properties[property] ?? '';
      },
   });

   if (probe) {
      document.createElement = (tagName) => {
         const node = originalCreateElement(tagName);

         node.getBoundingClientRect = () => probe;
         return node;
      };
   }

   using cleanup = deferCleanup(() => {
      globalThis.getComputedStyle = originalGetComputedStyle;
      document.createElement = originalCreateElement;
      delete window.innerWidth;
      delete document.documentElement;
   });

   return run();
}

function _lockPanzoom(scale) {
   const optionUpdates = [];

   return {
      optionUpdates,
      getScale: () => scale,
      setOptions: (options) => {
         optionUpdates.push(options);
      },
   };
}


installDomTestHooks({
   before: _mountZooMap,
});


test('Test_Fit_TestMissingInner_ExpectNull', () => {
   const fit = MapStageController.fit(null);

   assert.equal(fit, null);
});


test('Test_Fit_TestWideContainer_ExpectSlackOnHeight', () => {
   const fit = MapStageController.fit({
      clientWidth: WIDE_CONTAINER_WIDTH,
      clientHeight: WIDE_CONTAINER_HEIGHT,
   });
   const height = WIDE_CONTAINER_WIDTH / _contentAspect();

   assert.equal(fit.left, Position.FIRST);
   assert.equal(fit.width, WIDE_CONTAINER_WIDTH + MapStageController.COVER_SLACK_PX);
   assert.equal(fit.top, (WIDE_CONTAINER_HEIGHT - height) / 2);
   assert.equal(fit.height, height + MapStageController.COVER_SLACK_PX);
});


test('Test_Fit_TestCssZoomedFrame_ExpectClientSize', () => {
   const zoom = 1920 / 1512;
   const mapInner = {
      clientWidth: 1062,
      clientHeight: 691,
      getBoundingClientRect: () => ({
         width: 1061.625 * zoom,
         height: 690.75 * zoom,
      }),
   };
   const fit = MapStageController.fit(mapInner);

   assert.equal(fit.left, Position.FIRST);
   assert.equal(fit.top, Position.FIRST);
   assert.equal(fit.width, mapInner.clientWidth + MapStageController.COVER_SLACK_PX);
   assert.equal(fit.height, mapInner.clientHeight + MapStageController.COVER_SLACK_PX);
});


test('Test_ReferenceContainerSize_TestMissingInner_ExpectZero', () => {
   const size = MapStageController.referenceContainerSize(null);

   assert.equal(size.width, Position.FIRST);
   assert.equal(size.height, Position.FIRST);
});


test('Test_ReferenceContainerSize_TestMissingFrame_ExpectClientSize', () => {
   const mapInner = { clientWidth: 640, clientHeight: 480 };
   const size = _withReferenceFrame(mapInner, () => (
      MapStageController.referenceContainerSize(mapInner)
   ));

   assert.equal(size.width, mapInner.clientWidth);
   assert.equal(size.height, mapInner.clientHeight);
});


test('Test_ReferenceContainerSize_TestMeasuredFrame_ExpectViewportRemainder', () => {
   const mapInner = { clientWidth: 100, clientHeight: 80 };
   const size = _withReferenceFrame(mapInner, () => (
      MapStageController.referenceContainerSize(mapInner)
   ), {
      properties: {
         '--map-marker-panel-width': '405px',
         '--map-frame-height': '924px',
      },
      probe: {
         width: 405,
         height: 924,
         top: 0,
         left: 0,
         right: 405,
         bottom: 924,
      },
   });

   assert.equal(size.width, 1515);
   assert.equal(size.height, 924);
});


test('Test_ReferenceContainerSize_TestFixedMapFrame_ExpectMeasuredReferenceSize', () => {
   const mapInner = { clientWidth: 320, clientHeight: 208 };
   const size = _withReferenceFrame(mapInner, () => (
      MapStageController.referenceContainerSize(mapInner)
   ), {
      properties: {
         '--map-marker-reference-width': '1107px',
         '--map-marker-reference-height': '691px',
      },
      probe: { width: 1107, height: 691 },
   });

   assert.deepEqual(size, { width: 1107, height: 691 });
});


test('Test_ReferenceContainerSize_TestEmptyProbe_ExpectClientSize', () => {
   const mapInner = { clientWidth: 640, clientHeight: 480 };
   const size = _withReferenceFrame(mapInner, () => (
      MapStageController.referenceContainerSize(mapInner)
   ), {
      properties: {
         '--map-marker-panel-width': '405px',
         '--map-frame-height': '924px',
      },
   });

   assert.equal(size.width, mapInner.clientWidth);
   assert.equal(size.height, mapInner.clientHeight);
});


test('Test_MarkerLayerFrame_TestEmptyContainer_ExpectNull', () => {
   const frame = MapStageController.markerLayerFrame(Position.FIRST, Position.FIRST);

   assert.equal(frame, null);
});


test('Test_PlaceMarkerLayer_TestEmptyFrame_ExpectUnstyled', () => {
   const stage = document.createElement('div');
   const layer = document.createElement('div');

   layer.id = MapStageController.MARKER_LAYER_ID;
   stage.appendChild(layer);
   MapStageController.placeMarkerLayer(stage, {
      clientWidth: Position.FIRST,
      clientHeight: Position.FIRST,
   });

   assert.equal(layer.style.left, undefined);
});


test('Test_CoverRect_TestWiderContainer_ExpectVerticalOverflow', () => {
   const rect = MapStageController.coverRect(
      WIDE_CONTAINER_WIDTH,
      WIDE_CONTAINER_HEIGHT,
      MAP_WIDTH_PX,
      MAP_HEIGHT_PX
   );
   const height = WIDE_CONTAINER_WIDTH / _contentAspect();

   assert.equal(rect.left, Position.FIRST);
   assert.equal(rect.width, WIDE_CONTAINER_WIDTH);
   assert.equal(rect.height, height);
   assert.equal(rect.top, (WIDE_CONTAINER_HEIGHT - height) / 2);
});


test('Test_CoverRect_TestNarrowerContainer_ExpectHorizontalOverflow', () => {
   const rect = MapStageController.coverRect(
      NARROW_CONTAINER_WIDTH,
      NARROW_CONTAINER_HEIGHT,
      MAP_WIDTH_PX,
      MAP_HEIGHT_PX
   );
   const width = NARROW_CONTAINER_HEIGHT * _contentAspect();

   assert.equal(rect.top, Position.FIRST);
   assert.equal(rect.height, NARROW_CONTAINER_HEIGHT);
   assert.equal(rect.width, width);
   assert.equal(rect.left, (NARROW_CONTAINER_WIDTH - width) / 2);
});


test('Test_CoverRect_TestNonPositive_ExpectNull', () => {
   const rect = MapStageController.coverRect(
      Position.FIRST,
      WIDE_CONTAINER_HEIGHT,
      MAP_WIDTH_PX,
      MAP_HEIGHT_PX
   );

   assert.equal(rect, null);
});


test('Test_Apply_TestMissingStage_ExpectNoThrow', () => {
   const applied = MapStageController.apply(null, {
      clientWidth: WIDE_CONTAINER_WIDTH,
      clientHeight: WIDE_CONTAINER_HEIGHT,
   });

   assert.equal(applied, null);
});


test('Test_Apply_TestEmptyContainer_ExpectUnset', () => {
   const stage = document.createElement('div');

   MapStageController.apply(stage, {
      clientWidth: Position.FIRST,
      clientHeight: WIDE_CONTAINER_HEIGHT,
   });

   assert.equal(stage.style.width, undefined);
});


test('Test_FindStage_TestNoQuery_ExpectNull', () => {
   const stage = MapStageController.findStage({});

   assert.equal(stage, null);
});


test('Test_Mount_TestMissingMap_ExpectNull', () => {
   const stage = MapStageController.mount(null);

   assert.equal(stage, null);
});


test('Test_Mount_TestPrepend_ExpectCoverSizedStage', () => {
   const originalObserver = globalThis.ResizeObserver;
   const observed = [];
   globalThis.ResizeObserver = class ResizeObserver {
      constructor(callback) {
         this.callback = callback;
      }

      observe(target) {
         observed.push(target);
         this.callback();
      }
   };
   const mapInner = _stageBox(document.createElement('div'));
   const zooMapMount = document.createElement('div');
   zooMapMount.id = 'zooMapMount';
   mapInner.appendChild(zooMapMount);
   mapInner.prepend = (stage) => {
      stage.parentElement = mapInner;
      mapInner.children.unshift(stage);
   };

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
   });

   const stage = MapStageController.mount(mapInner);
   const height = WIDE_CONTAINER_WIDTH / _contentAspect();

   assert.equal(stage.id, MapStageController.STAGE_ID);
   assert.equal(mapInner.children.at(Position.FIRST), stage);
   assert.equal(zooMapMount.parentElement, stage);
   assert.equal(stage.style.width, `${WIDE_CONTAINER_WIDTH + MapStageController.COVER_SLACK_PX}px`);
   assert.equal(stage.style.height, `${height + MapStageController.COVER_SLACK_PX}px`);
   assert.equal(stage.style.left, `${Position.FIRST}px`);
   assert.equal(stage.style.top, `${Position.FIRST}px`);
   assert.equal(observed.at(Position.FIRST), mapInner);
   assert.equal(observed.length, Position.SECOND);
});


test('Test_Mount_TestExistingStage_ExpectReuse', () => {
   const originalObserver = globalThis.ResizeObserver;
   globalThis.ResizeObserver = class ResizeObserver {
      observe() {}
   };
   const mapInner = _stageBox(document.createElement('div'));
   mapInner.prepend = (stage) => {
      stage.parentElement = mapInner;
      mapInner.children.unshift(stage);
   };

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
   });

   const firstStage = MapStageController.mount(mapInner);
   mapInner.clientWidth = NARROW_CONTAINER_WIDTH;
   mapInner.clientHeight = NARROW_CONTAINER_HEIGHT;
   const secondStage = MapStageController.mount(mapInner);
   const width = NARROW_CONTAINER_HEIGHT * _contentAspect();

   assert.equal(secondStage, firstStage);
   assert.equal(secondStage.style.height, `${NARROW_CONTAINER_HEIGHT + MapStageController.COVER_SLACK_PX}px`);
   assert.equal(secondStage.style.top, `${Position.FIRST}px`);
   assert.equal(secondStage.style.left, `${Position.FIRST}px`);
   assert.equal(secondStage.style.width, `${width + MapStageController.COVER_SLACK_PX}px`);
});


test('Test_Mount_TestWithoutPrepend_ExpectAppended', () => {
   const originalObserver = globalThis.ResizeObserver;
   delete globalThis.ResizeObserver;
   const mapInner = _stageBox(document.createElement('div'));

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
   });

   const stage = MapStageController.mount(mapInner);

   assert.equal(mapInner.children.at(Position.LAST), stage);
   assert.equal(stage.style.width, `${WIDE_CONTAINER_WIDTH + MapStageController.COVER_SLACK_PX}px`);
});


test('Test_Apply_TestNoMarkerLayer_ExpectStageSize', () => {
   const stage = document.createElement('div');
   const mapInner = {
      clientWidth: WIDE_CONTAINER_WIDTH,
      clientHeight: WIDE_CONTAINER_HEIGHT,
   };

   const rect = MapStageController.apply(stage, mapInner);

   assert.equal(rect.width, WIDE_CONTAINER_WIDTH + MapStageController.COVER_SLACK_PX);
   assert.equal(stage.querySelector(`#${MapStageController.MARKER_LAYER_ID}`), null);
});


test('Test_Apply_TestMissingContainer_ExpectUnset', () => {
   const stage = document.createElement('div');

   MapStageController.apply(stage, null);

   assert.equal(stage.style.width, undefined);
});


test('Test_SyncPan_TestScaleOne_ExpectCentered', () => {
   const pans = [];
   const optionUpdates = [];
   const rect = { left: -40, top: 0 };

   MapStageController.syncPan({
      setOptions: (options) => {
         optionUpdates.push(options);
      },
      getScale: () => 1,
      pan: (x, y, options) => {
         pans.push({ x, y, options });
      },
   }, rect);

   assert.equal(pans.at(Position.FIRST).x, rect.left);
   assert.equal(pans.at(Position.FIRST).y, rect.top);
   assert.equal(pans.at(Position.FIRST).options.animate, false);
   assert.deepEqual(optionUpdates, [{ startX: rect.left, startY: rect.top, disableXAxis: false, disableYAxis: false }]);
});


test('Test_SyncPan_TestZoomed_ExpectCurrentPan', () => {
   const pans = [];
   const optionUpdates = [];
   const currentPan = { x: 5, y: -8 };
   const rect = { left: -40, top: 0 };

   MapStageController.syncPan({
      setOptions: (options) => {
         optionUpdates.push(options);
      },
      getScale: () => 2,
      getPan: () => currentPan,
      pan: (x, y) => {
         pans.push({ x, y });
      },
   }, rect);

   assert.equal(pans.at(Position.FIRST).x, currentPan.x);
   assert.equal(pans.at(Position.FIRST).y, currentPan.y);
   assert.deepEqual(optionUpdates, [{ startX: rect.left, startY: rect.top, disableXAxis: false, disableYAxis: false }]);
});


test('Test_Mount_TestMarkerLayer_ExpectAnchoredToFirstFrame', () => {
   const originalObserver = globalThis.ResizeObserver;
   delete globalThis.ResizeObserver;
   const mapInner = _stageBox(document.createElement('div'));

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
   });

   const stage = MapStageController.mount(mapInner);
   const layer = stage.querySelector(`#${MapStageController.MARKER_LAYER_ID}`);
   const rect = MapStageController.frameFor(mapInner);
   const stageWidth = rect.width + MapStageController.COVER_SLACK_PX;
   const stageHeight = rect.height + MapStageController.COVER_SLACK_PX;

   assert.equal(layer.style.left, `${(-rect.left / stageWidth) * 100}%`);
   assert.equal(layer.style.top, `${(-rect.top / stageHeight) * 100}%`);
   assert.equal(layer.style.width, `${(mapInner.clientWidth / stageWidth) * 100}%`);
   assert.equal(layer.style.height, `${(mapInner.clientHeight / stageHeight) * 100}%`);
});


test('Test_Apply_TestResize_ExpectMarkerLayerStays', () => {
   const stage = document.createElement('div');
   const layer = document.createElement('div');
   const mapInner = _stageBox({ clientWidth: 0, clientHeight: 0 });

   layer.id = MapStageController.MARKER_LAYER_ID;
   stage.appendChild(layer);
   MapStageController.apply(stage, mapInner);

   const anchored = {
      left: layer.style.left,
      top: layer.style.top,
      width: layer.style.width,
      height: layer.style.height,
   };
   const resized = MapStageController.coverRect(
      NARROW_CONTAINER_WIDTH,
      NARROW_CONTAINER_HEIGHT,
      MAP_WIDTH_PX,
      MAP_HEIGHT_PX
   );

   mapInner.clientWidth = NARROW_CONTAINER_WIDTH;
   mapInner.clientHeight = NARROW_CONTAINER_HEIGHT;
   MapStageController.apply(stage, mapInner);

   assert.equal(layer.style.left, anchored.left);
   assert.equal(layer.style.top, anchored.top);
   assert.equal(layer.style.width, anchored.width);
   assert.equal(layer.style.height, anchored.height);
   assert.equal(stage.style.width, `${resized.width + MapStageController.COVER_SLACK_PX}px`);
});


test('Test_Mount_TestOnFrame_ExpectRect', () => {
   const originalObserver = globalThis.ResizeObserver;
   const frames = [];
   globalThis.ResizeObserver = class ResizeObserver {
      constructor(callback) {
         this.callback = callback;
      }

      observe() {
         this.callback();
      }
   };
   const mapInner = _stageBox(document.createElement('div'));
   mapInner.prepend = (stage) => {
      stage.parentElement = mapInner;
      mapInner.children.unshift(stage);
   };

   using cleanup = deferCleanup(() => {
      globalThis.ResizeObserver = originalObserver;
   });

   MapStageController.mount(mapInner, (rect) => {
      frames.push(rect);
   });
   const height = WIDE_CONTAINER_WIDTH / _contentAspect();

   assert.equal(frames.at(Position.FIRST).width, WIDE_CONTAINER_WIDTH + MapStageController.COVER_SLACK_PX);
   assert.equal(frames.at(Position.FIRST).height, height + MapStageController.COVER_SLACK_PX);
   assert.equal(frames.at(Position.FIRST).top, (WIDE_CONTAINER_HEIGHT - height) / 2);
});


test('Test_SyncAxisLock_TestBaseScaleFittedWidth_ExpectWidthLocked', () => {
   const mapInner = _stageBox(document.createElement('div'));
   const panzoom = _lockPanzoom(1);

   MapStageController.syncAxisLock(panzoom, mapInner);

   assert.deepEqual(panzoom.optionUpdates, [{ disableXAxis: true, disableYAxis: false }]);
});


test('Test_SyncAxisLock_TestBaseScaleOverflowingWidth_ExpectHeightLocked', () => {
   const mapInner = _stageBox(document.createElement('div'));
   mapInner.clientWidth = NARROW_CONTAINER_WIDTH;
   mapInner.clientHeight = NARROW_CONTAINER_HEIGHT;
   const panzoom = _lockPanzoom(1);

   MapStageController.syncAxisLock(panzoom, mapInner);

   assert.deepEqual(panzoom.optionUpdates, [{ disableXAxis: false, disableYAxis: true }]);
});


test('Test_SyncAxisLock_TestZoomed_ExpectAxesUnlocked', () => {
   const mapInner = _stageBox(document.createElement('div'));
   const panzoom = _lockPanzoom(2);

   MapStageController.syncAxisLock(panzoom, mapInner);

   assert.deepEqual(panzoom.optionUpdates, [{ disableXAxis: false, disableYAxis: false }]);
});


test('Test_SyncAxisLock_TestMissingInner_ExpectNoChange', () => {
   const panzoom = _lockPanzoom(1);

   MapStageController.syncAxisLock(panzoom, null);

   assert.deepEqual(panzoom.optionUpdates, []);
});


test('Test_Fit_TestMapAspectContainer_ExpectStageMatchesContainer', () => {
   const fit = MapStageController.fit({
      clientWidth: MAP_WIDTH_PX,
      clientHeight: MAP_HEIGHT_PX,
   });

   assert.equal(fit.left, Position.FIRST);
   assert.equal(fit.top, Position.FIRST);
   assert.equal(fit.width, MAP_WIDTH_PX + MapStageController.COVER_SLACK_PX);
   assert.equal(fit.height, MAP_HEIGHT_PX + MapStageController.COVER_SLACK_PX);
});
