import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { AppConfig } from '../../../scripts/config/appConfig.js';
import { PanzoomAdapter } from '../../../scripts/map/panzoomAdapter.js';
import { PanzoomLabelPresenter } from '../../../scripts/map/panzoomLabelPresenter.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


let _stackedMatches = false;
let _parent = null;
let _mapInner = null;
let _zoomCalls = [];
let _touchActions = [];
let _scale = 1;
let _mediaListeners = [];
let _originalPanzoom = null;
let _originalMatchMedia = null;
let _testWindow = null;


beforeEach(() => {
   _stackedMatches = false;
   _zoomCalls = [];
   _touchActions = [];
   _scale = 1;
   _mediaListeners = [];
   _parent = document.createElement('div');
   _mapInner = document.createElement('div');
   _parent.appendChild(_mapInner);
   _originalPanzoom = globalThis.Panzoom;
   _testWindow = window;
   _originalMatchMedia = window.matchMedia;
   window.matchMedia = () => ({
      matches: _stackedMatches,
      addEventListener: (_event, listener) => {
         _mediaListeners.push(listener);
      },
   });
   globalThis.Panzoom = () => ({
      zoomWithWheel: () => { _zoomCalls.push(true); },
      setOptions: (options) => { _touchActions.push(options.touchAction); },
      getScale: () => _scale,
   });
});


afterEach(() => {
   globalThis.Panzoom = _originalPanzoom;
   _testWindow.matchMedia = _originalMatchMedia;
});


function _installPanzoom() {
   const parent = document.createElement('div');
   const mapInner = document.createElement('div');
   parent.appendChild(mapInner);
   const originalGlobal = globalThis.Panzoom;
   globalThis.Panzoom = () => ({
      zoomWithWheel: () => {},
      setOptions: () => {},
      getScale: () => 1,
   });

   return {
      mapInner,
      restore() {
         globalThis.Panzoom = originalGlobal;
      },
   };
}


test('Test_CreatePanzoom_TestStackedPlainWheel_ExpectNoZoom', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _parent.listeners.wheel({ ctrlKey: false, metaKey: false });

   assert.equal(_zoomCalls.length, 0);
});


test('Test_CreatePanzoom_TestStackedCtrlWheel_ExpectZoom', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _parent.listeners.wheel({ ctrlKey: true, metaKey: false });

   assert.equal(_zoomCalls.length, 1);
});


test('Test_CreatePanzoom_TestWidePlainWheel_ExpectZoom', () => {
   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _parent.listeners.wheel({ ctrlKey: false, metaKey: false });

   assert.equal(_zoomCalls.length, 1);
});


test('Test_CreatePanzoom_TestStackedLayout_ExpectVerticalTouchScrollAllowed', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });

   assert.deepEqual(_touchActions, [PanzoomAdapter.STACKED_TOUCH_ACTION]);
});


test('Test_CreatePanzoom_TestLayoutChange_ExpectTouchActionSynced', () => {
   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _stackedMatches = true;
   _mediaListeners[0]();

   assert.deepEqual(_touchActions, [
      PanzoomAdapter.DEFAULT_TOUCH_ACTION,
      PanzoomAdapter.STACKED_TOUCH_ACTION,
   ]);
});


test('Test_CreatePanzoom_TestStackedZoomedIn_ExpectTouchPanInEveryDirection', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _scale = 2;
   _mapInner.listeners.panzoomzoom();

   assert.equal(_touchActions.at(-1), PanzoomAdapter.DEFAULT_TOUCH_ACTION);
});


test('Test_CreatePanzoom_TestStackedReset_ExpectVerticalTouchScrollAllowed', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _scale = 2;
   _mapInner.listeners.panzoomzoom();
   _scale = 1;
   _mapInner.listeners.panzoomreset();

   assert.equal(_touchActions.at(-1), PanzoomAdapter.STACKED_TOUCH_ACTION);
});


test('Test_CreatePanzoom_TestStackedZoomedBackOut_ExpectVerticalTouchScrollAllowed', () => {
   _stackedMatches = true;

   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _scale = 2;
   _mapInner.listeners.panzoomzoom();
   _scale = 1;
   _mapInner.listeners.panzoomzoom();

   assert.equal(_touchActions.at(-1), PanzoomAdapter.STACKED_TOUCH_ACTION);
});


test('Test_CreatePanzoom_TestLayoutChangeWhileZoomedIn_ExpectTouchPanInEveryDirection', () => {
   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   _scale = 2;
   _stackedMatches = true;
   _mediaListeners[0]();

   assert.equal(_touchActions.at(-1), PanzoomAdapter.DEFAULT_TOUCH_ACTION);
});


test('Test_CreatePanzoom_TestWideLayout_ExpectDefaultTouchAction', () => {
   PanzoomAdapter.createPanzoom(_mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });

   assert.deepEqual(_touchActions, [PanzoomAdapter.DEFAULT_TOUCH_ACTION]);
});


test('Test_CreatePanzoom_TestContain_ExpectWiredPanzoom', () => {
   const parent = document.createElement('div');
   const mapInner = document.createElement('div');
   parent.appendChild(mapInner);
   const contain = AppConfig.DEFAULT_MAP_CONTAIN;
   const panzoom = {
      zoomWithWheel: () => {},
      setOptions: () => {},
   };
   const originalGlobal = globalThis.Panzoom;
   const originalHandler = PanzoomLabelPresenter.createSvgLabelVisibilityHandler;
   const visibilityCalls = [];

   globalThis.Panzoom = (el, options) => {
      assert.equal(el, mapInner);
      assert.equal(options.minScale, 1);
      assert.equal(options.maxScale, 10);
      assert.equal(options.overflow, 'clip');
      assert.equal(options.contain, contain);
      assert.equal(options.startX, Position.FIRST);
      assert.equal(options.startY, Position.FIRST);
      return panzoom;
   };
   PanzoomLabelPresenter.createSvgLabelVisibilityHandler = () => {
      const handler = () => { visibilityCalls.push(true); };
      return handler;
   };

   const result = PanzoomAdapter.createPanzoom(mapInner, { contain });

   assert.equal(result, panzoom);
   assert.equal(typeof parent.listeners.wheel, 'function');
   assert.equal(typeof mapInner.listeners.panzoomchange, 'function');
   assert.equal(visibilityCalls.length, Position.SECOND);
   globalThis.Panzoom = originalGlobal;
   PanzoomLabelPresenter.createSvgLabelVisibilityHandler = originalHandler;
});


test('Test_CreatePanzoom_TestRightPointerDown_ExpectStopped', () => {
   const { mapInner, restore } = _installPanzoom();

   PanzoomAdapter.createPanzoom(mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   let stopped = false;
   mapInner.listeners.pointerdown({
      button: 2,
      stopImmediatePropagation() {
         stopped = true;
      },
   });

   assert.equal(stopped, true);
   restore();
});


test('Test_CreatePanzoom_TestPrimaryPointerDown_ExpectContinues', () => {
   const { mapInner, restore } = _installPanzoom();

   PanzoomAdapter.createPanzoom(mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   let stopped = false;
   mapInner.listeners.pointerdown({
      button: 0,
      stopImmediatePropagation() {
         stopped = true;
      },
   });

   assert.equal(stopped, false);
   restore();
});


test('Test_CreatePanzoom_TestDragStart_ExpectPrevented', () => {
   const { mapInner, restore } = _installPanzoom();

   PanzoomAdapter.createPanzoom(mapInner, { contain: AppConfig.DEFAULT_MAP_CONTAIN });
   let prevented = false;
   mapInner.listeners.dragstart({
      preventDefault() {
         prevented = true;
      },
   });

   assert.equal(prevented, true);
   restore();
});
