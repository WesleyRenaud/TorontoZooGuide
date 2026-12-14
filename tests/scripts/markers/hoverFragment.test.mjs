import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { HoverFragment } from '../../../scripts/markers/hoverFragment.js';

const AFRICAN_LION = 'African Lion';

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
      getBoundingClientRect: () => ({ left: 40, top, width: 20, height: 12 }),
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


beforeEach(() => {
   _installTooltipUnit();
   globalThis.window = { innerWidth: 500, innerHeight: 400 };
   _originalAddEventListener = document.addEventListener;
   document.addEventListener = (type, handler) => {
      if (type === 'keydown') {
         _keydownHandler = handler;
      }
   };
   _hoverTooltipEl = _createHoverTooltipEl();
   _hover = HoverFragment.createHoverTooltip(_hoverTooltipEl);
});


afterEach(() => {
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
