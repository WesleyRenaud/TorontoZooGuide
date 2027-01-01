import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { HoverFragment } from '../../../scripts/markers/hoverFragment.js';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;
const RED_PANDA = TestPlaces.animals.RED_PANDA;

function _installTooltipUnit() {
   globalThis.document = {
      documentElement: {
         appendChild() {},
      },
      addEventListener() {},
      createElement() {
         return {
            style: {},
            getBoundingClientRect() {
               return { width: 1 };
            },
            remove() {},
         };
      },
   };
}


function _markerAt(top) {
   return {
      getBoundingClientRect: () => ({ left: 40, right: 60, top, bottom: top + 12, width: 20, height: 12 }),
   };
}


let _hoverTooltipEl = null;
let _hover = null;
let _keydownHandler = null;
let _originalAddEventListener = null;


function _createHoverTooltipEl() {
   return {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ width: 60, height: 20 }),
   };
}


function _pressKey(key) {
   _keydownHandler({ key });
}


const _MARKER_TOP = 70;
const _POINTER_IN_GAP = { clientX: 50, clientY: 66 };
const _POINTER_ON_LABEL = { clientX: 50, clientY: 50 };
const _POINTER_OUTSIDE = { clientX: 200, clientY: 200 };


let _pointerMoveHandler = null;
let _watchingPointer = false;


function _labelAboveMarker() {
   return {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ left: 20, right: 80, top: 42, bottom: 62, width: 60, height: 20 }),
   };
}


function _movePointer(point) {
   if (!_pointerMoveHandler) return;
   _pointerMoveHandler(point);
}


beforeEach(() => {
   _installTooltipUnit();
   globalThis.window = { innerWidth: 500, innerHeight: 400 };
   _originalAddEventListener = document.addEventListener;
   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         _keydownHandler = handler;
      }
      if (type === 'pointermove') {
         _pointerMoveHandler = handler;
         _watchingPointer = true;
      }
   };
   document.removeEventListener = (type, handler) => {
      if (type === 'pointermove' && _pointerMoveHandler === handler) {
         _pointerMoveHandler = null;
         _watchingPointer = false;
      }
   };
   _hoverTooltipEl = _createHoverTooltipEl();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
});


afterEach(() => {
   _pointerMoveHandler = null;
   _watchingPointer = false;
   document.addEventListener = _originalAddEventListener;
   _keydownHandler = null;
});


test('Test_CreateHoverTooltip_TestShow_ExpectVisible', () => {
   _installTooltipUnit();
   globalThis.window = { ...(globalThis.window || {}), innerWidth: 500, innerHeight: 400 };
   const species = AFRICAN_LION;
   const hoverTooltipEl = {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ width: 60, height: 20 }),
   };
   const hover = HoverFragment.createHoverTooltip(hoverTooltipEl);

   hover.show(species, _markerAt(70));

   assert.equal(hoverTooltipEl.textContent, species);
   assert.equal(hoverTooltipEl.style.display, 'block');
   assert.match(hoverTooltipEl.style.left, /px$/);
});


test('Test_CreateHoverTooltip_TestMove_ExpectStaysOnMarker', () => {
   _installTooltipUnit();
   globalThis.window = { ...(globalThis.window || {}), innerWidth: 500, innerHeight: 400 };
   const hoverTooltipEl = {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ width: 60, height: 20 }),
   };
   const hover = HoverFragment.createHoverTooltip(hoverTooltipEl);
   hover.show(AFRICAN_LION, _markerAt(70));
   const left = hoverTooltipEl.style.left;
   const top = hoverTooltipEl.style.top;

   hover.move({ clientX: 400, clientY: 300 });

   assert.equal(hoverTooltipEl.style.left, left);
   assert.equal(hoverTooltipEl.style.top, top);
});


test('Test_CreateHoverTooltip_TestReposition_ExpectFollowsMarker', () => {
   _installTooltipUnit();
   globalThis.window = { ...(globalThis.window || {}), innerWidth: 500, innerHeight: 400 };
   let markerTop = 70;
   const markerEl = {
      getBoundingClientRect: () => ({ left: 40, top: markerTop, width: 20, height: 12 }),
   };
   const hoverTooltipEl = {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ width: 60, height: 20 }),
   };
   const hover = HoverFragment.createHoverTooltip(hoverTooltipEl);
   hover.show(AFRICAN_LION, markerEl);
   const top = hoverTooltipEl.style.top;

   markerTop = 110;
   hover.reposition();

   assert.notEqual(hoverTooltipEl.style.top, top);
});


test('Test_CreateHoverTooltip_TestHide_ExpectHidden', () => {
   _installTooltipUnit();
   globalThis.window = { ...(globalThis.window || {}), innerWidth: 500, innerHeight: 400 };
   const hoverTooltipEl = {
      style: { display: 'none' },
      textContent: '',
      getBoundingClientRect: () => ({ width: 60, height: 20 }),
   };
   const hover = HoverFragment.createHoverTooltip(hoverTooltipEl);
   hover.show(AFRICAN_LION, _markerAt(80));

   hover.hide();

   assert.equal(hoverTooltipEl.style.display, 'none');
});


test('Test_CreateHoverTooltip_TestEscapeKey_ExpectHidden', () => {
   _hover.show(AFRICAN_LION, _markerAt(70));

   _pressKey('Escape');

   assert.equal(_hoverTooltipEl.style.display, 'none');
});


test('Test_CreateHoverTooltip_TestOtherKey_ExpectStillVisible', () => {
   _hover.show(AFRICAN_LION, _markerAt(70));

   _pressKey('Enter');

   assert.equal(_hoverTooltipEl.style.display, 'block');
});


test('Test_CreateHoverTooltip_TestLeaveIntoLabel_ExpectStaysVisible', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   _hover.show(AFRICAN_LION, _markerAt(_MARKER_TOP));

   _hover.leave(_POINTER_IN_GAP);
   _movePointer(_POINTER_ON_LABEL);

   assert.equal(_hoverTooltipEl.style.display, 'block');
   assert.equal(_watchingPointer, true);
});


test('Test_CreateHoverTooltip_TestLeaveAway_ExpectHidden', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   _hover.show(AFRICAN_LION, _markerAt(_MARKER_TOP));

   _hover.leave(_POINTER_OUTSIDE);

   assert.equal(_hoverTooltipEl.style.display, 'none');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestPointerLeavesLabel_ExpectHiddenAndListenerRemoved', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   _hover.show(AFRICAN_LION, _markerAt(_MARKER_TOP));
   _hover.leave(_POINTER_IN_GAP);

   _movePointer(_POINTER_OUTSIDE);

   assert.equal(_hoverTooltipEl.style.display, 'none');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestHideWhileWatching_ExpectListenerRemoved', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   _hover.show(AFRICAN_LION, _markerAt(_MARKER_TOP));
   _hover.leave(_POINTER_IN_GAP);
   _hover.leave(_POINTER_ON_LABEL);

   _hover.hide();

   assert.equal(_hoverTooltipEl.style.display, 'none');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestOtherMarkerShownWhileWatching_ExpectShowsOtherMarker', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   _hover.show(AFRICAN_LION, _markerAt(_MARKER_TOP));
   _hover.leave(_POINTER_IN_GAP);

   _hover.show(RED_PANDA, _markerAt(_MARKER_TOP - 22));

   assert.equal(_hoverTooltipEl.textContent, RED_PANDA);
   assert.equal(_hoverTooltipEl.style.display, 'block');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestSameMarkerShownAgain_ExpectStopsWatching', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
   const markerEl = _markerAt(_MARKER_TOP);
   _hover.show(AFRICAN_LION, markerEl);
   _hover.leave(_POINTER_IN_GAP);

   _hover.show(AFRICAN_LION, markerEl);

   assert.equal(_hoverTooltipEl.style.display, 'block');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestLeaveWhenHidden_ExpectStaysHidden', () => {
   _hoverTooltipEl = _labelAboveMarker();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);

   _hover.leave(_POINTER_IN_GAP);

   assert.equal(_hoverTooltipEl.style.display, 'none');
   assert.equal(_watchingPointer, false);
});


test('Test_CreateHoverTooltip_TestRepositionWithDetachedMarker_ExpectHidden', () => {
   const markerEl = { ..._markerAt(_MARKER_TOP), isConnected: false };
   _hover.show(AFRICAN_LION, markerEl);

   _hover.reposition();

   assert.equal(_hoverTooltipEl.style.display, 'none');
});


test('Test_CreateHoverTooltip_TestDetachedHoveredMarkerWithSelection_ExpectSelectedLabel', () => {
   _hover.select(AFRICAN_LION, _markerAt(_MARKER_TOP));
   const other = { ..._markerAt(_MARKER_TOP), isConnected: true };
   _hover.show(RED_PANDA, other);
   other.isConnected = false;

   _hover.reposition();

   assert.equal(_hoverTooltipEl.textContent, AFRICAN_LION);
   assert.equal(_hoverTooltipEl.style.display, 'block');
});


test('Test_CreateHoverTooltip_TestLeaveHiddenHoveredMarkerWithSelection_ExpectSelectedLabel', () => {
   _hover.select(AFRICAN_LION, _markerAt(_MARKER_TOP));
   _hover.show('', _markerAt(_MARKER_TOP));

   _hover.leave(_POINTER_OUTSIDE);

   assert.equal(_hoverTooltipEl.textContent, AFRICAN_LION);
   assert.equal(_hoverTooltipEl.style.display, 'block');
});
