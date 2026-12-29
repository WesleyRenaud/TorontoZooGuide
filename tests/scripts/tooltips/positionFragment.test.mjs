import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { PositionFragment } from '../../../scripts/tooltips/positionFragment.js';


beforeEach(() => {
   globalThis.window = { innerHeight: 800 };
   globalThis.document = {
      createElement: () => ({
         style: {},
         dataset: {},
         setAttribute() {},
      }),
   };
});


afterEach(() => {
   delete globalThis.window;
   delete globalThis.document;
});


function _makeTooltip({ width, height, parent, mapInner = parent }) {
   const tooltipEl = {
      style: {
         left: '0px',
         top: '0px',
         setProperty(name, value) {
            this[name] = value;
         },
      },
      dataset: {},
      offsetParent: null,
      nextElementSibling: null,
      after(element) {
         this.nextElementSibling = element;
      },
      parentElement: { getBoundingClientRect: () => parent },
      mapInner: { getBoundingClientRect: () => mapInner },
      getBoundingClientRect() {
         const left = parent.left + Number.parseFloat(tooltipEl.style.left);
         const top = parent.top + Number.parseFloat(tooltipEl.style.top);
         return { left, top, right: left + width, bottom: top + height, width, height };
      },
   };
   return tooltipEl;
}

function _makeMarker(rect) {
   return { getBoundingClientRect: () => rect };
}

const DESKTOP_PARENT = { left: 0, top: 0, right: 1000, bottom: 700, width: 1000, height: 700 };


test('Test_PositionTooltip_TestTallPopupCoversCentredMarker_ExpectBesideOnRight', () => {
   const tooltipEl = _makeTooltip({ width: 300, height: 500, parent: DESKTOP_PARENT, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 490, top: 340, right: 510, bottom: 360, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '522px');
   assert.equal(tooltipEl.style.top, '100px');
});


test('Test_PositionTooltip_TestTallPopupNearRightEdge_ExpectBesideOnLeft', () => {
   const tooltipEl = _makeTooltip({ width: 300, height: 500, parent: DESKTOP_PARENT, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 900, top: 340, right: 920, bottom: 360, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '588px');
});


test('Test_PositionTooltip_TestMarkerNearRightEdgeWithoutGapRoom_ExpectPopupAgainstRightEdge', () => {
   const parent = { left: 0, top: 0, right: 450, bottom: 300, width: 450, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 120, top: 150, right: 123, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '132px');
});


test('Test_PositionTooltip_TestMarkerNearLeftEdgeWithoutGapRoom_ExpectPopupAgainstLeftEdge', () => {
   const parent = { left: 0, top: 0, right: 450, bottom: 300, width: 450, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 322, top: 150, right: 325, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '0px');
});


test('Test_PositionTooltip_TestNoRoomBesideMarker_ExpectOriginalClampedPlacement', () => {
   const parent = { left: 0, top: 0, right: 340, bottom: 300, width: 340, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 160, top: 150, right: 163, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '12px');
   assert.equal(tooltipEl.style.top, '12px');
});


test('Test_PositionTooltip_TestMarkerLowInMap_ExpectBesidePopupClampedToMapBottom', () => {
   const parent = { left: 0, top: 0, right: 1000, bottom: 700, width: 1000, height: 700 };
   const mapInner = { left: 0, top: 100, right: 1000, bottom: 700, width: 1000, height: 600 };
   const tooltipEl = _makeTooltip({ width: 300, height: 500, parent, mapInner });
   const markerEl = _makeMarker({ left: 490, top: 440, right: 510, bottom: 460, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '522px');
   assert.equal(tooltipEl.style.top, '188px');
});


test('Test_PositionTooltip_TestMarkerHighInMap_ExpectBesidePopupClampedToMapTop', () => {
   const parent = { left: 0, top: 0, right: 1000, bottom: 700, width: 1000, height: 700 };
   const mapInner = { left: 0, top: 100, right: 1000, bottom: 700, width: 1000, height: 600 };
   const tooltipEl = _makeTooltip({ width: 300, height: 560, parent, mapInner });
   const markerEl = _makeMarker({ left: 490, top: 110, right: 510, bottom: 130, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.top, '112px');
});


test('Test_PositionTooltip_TestRects_ExpectClampedStyle', () => {
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent: { left: 0, top: 0, width: 400, height: 300 } });
   const markerEl = _makeMarker({ left: 100, top: 80, right: 120, bottom: 100, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.match(tooltipEl.style.left, /px$/);
   assert.match(tooltipEl.style.top, /px$/);
});


test('Test_PositionTooltip_TestNearTop_ExpectFlipsBelow', () => {
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent: { left: 0, top: 0, width: 400, height: 300 } });
   const markerEl = _makeMarker({ left: 100, top: 10, right: 120, bottom: 30, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.ok(Number.parseFloat(tooltipEl.style.top) >= 12);
});


test('Test_PositionTooltip_TestMapTopScrolledOff_ExpectTopInsideScreen', () => {
   const tooltipEl = _makeTooltip({ width: 100, height: 200, parent: { left: 0, top: -300, width: 400, height: 1000 } });
   const markerEl = _makeMarker({ left: 100, top: 50, right: 120, bottom: 70, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.equal(tooltipEl.style.top, '382px');
});


test('Test_PositionTooltip_TestPopupAboveMarker_ExpectPointerOnBottomEdge', () => {
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent: { left: 0, top: 0, width: 400, height: 300 }, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 100, top: 80, right: 120, bottom: 100, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'bottom');
   assert.equal(tooltipEl.nextElementSibling.style.left, '110px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '68px');
});


test('Test_PositionTooltip_TestPopupBelowMarker_ExpectPointerOnTopEdge', () => {
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent: { left: 0, top: 0, width: 400, height: 300 }, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 100, top: 10, right: 120, bottom: 30, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'top');
   assert.equal(tooltipEl.nextElementSibling.style.left, '110px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '42px');
});


test('Test_PositionTooltip_TestPopupRightOfMarker_ExpectPointerOnLeftEdge', () => {
   const tooltipEl = _makeTooltip({ width: 300, height: 500, parent: DESKTOP_PARENT, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 490, top: 340, right: 510, bottom: 360, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'left');
   assert.equal(tooltipEl.nextElementSibling.style.left, '522px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '350px');
});


test('Test_PositionTooltip_TestPopupLeftOfMarker_ExpectPointerOnRightEdge', () => {
   const tooltipEl = _makeTooltip({ width: 300, height: 500, parent: DESKTOP_PARENT, mapInner: DESKTOP_PARENT });
   const markerEl = _makeMarker({ left: 900, top: 340, right: 920, bottom: 360, width: 20, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'right');
   assert.equal(tooltipEl.nextElementSibling.style.left, '888px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '350px');
});


test('Test_PositionTooltip_TestPopupOverlapsMarker_ExpectNoPointer', () => {
   const parent = { left: 0, top: 0, right: 340, bottom: 300, width: 340, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 160, top: 150, right: 163, bottom: 153, width: 3, height: 3 });
   tooltipEl.dataset.pointer = 'bottom';

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, undefined);
});


test('Test_PositionTooltip_TestMarkerNearPopupCorner_ExpectPointerClearOfCorner', () => {
   const parent = { left: 0, top: 0, width: 400, height: 300 };
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 0, top: 90, right: 10, bottom: 110, width: 10, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'bottom');
   assert.equal(tooltipEl.nextElementSibling.style.left, '24px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '78px');
});


test('Test_PositionTooltip_TestMarkerPastPopupFarCorner_ExpectPointerClearOfCorner', () => {
   const parent = { left: 0, top: 0, width: 400, height: 300 };
   const tooltipEl = _makeTooltip({ width: 100, height: 50, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 390, top: 90, right: 400, bottom: 110, width: 10, height: 20 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.dataset.pointer, 'bottom');
   assert.equal(tooltipEl.nextElementSibling.style.left, '376px');
   assert.equal(tooltipEl.nextElementSibling.style.top, '78px');
});
