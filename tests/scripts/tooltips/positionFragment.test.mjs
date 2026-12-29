import assert from 'node:assert/strict';
import test, { afterEach, beforeEach } from 'node:test';

import { PositionFragment } from '../../../scripts/tooltips/positionFragment.js';


beforeEach(() => {
   globalThis.window = { innerHeight: 800 };
});


afterEach(() => {
   delete globalThis.window;
});


function _makeTooltip({ width, height, parent, mapInner }) {
   return {
      style: {},
      offsetParent: null,
      parentElement: { getBoundingClientRect: () => parent },
      mapInner: { getBoundingClientRect: () => mapInner },
      getBoundingClientRect: () => ({ width, height }),
   };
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
   const tooltipEl = {
      style: {},
      offsetParent: null,
      parentElement: {
         getBoundingClientRect: () => ({ left: 0, top: 0, width: 400, height: 300 }),
      },
      getBoundingClientRect: () => ({ width: 100, height: 50, left: 0, top: 0, bottom: 50 }),
   };
   const markerEl = {
      getBoundingClientRect: () => ({ left: 100, top: 80, width: 20, height: 20, bottom: 100 }),
   };

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.match(tooltipEl.style.left, /px$/);
   assert.match(tooltipEl.style.top, /px$/);
});


test('Test_PositionTooltip_TestNearTop_ExpectFlipsBelow', () => {
   const tooltipEl = {
      style: {},
      offsetParent: null,
      parentElement: {
         getBoundingClientRect: () => ({ left: 0, top: 0, width: 400, height: 300 }),
      },
      getBoundingClientRect: () => ({ width: 100, height: 50, left: 0, top: 0, bottom: 50 }),
   };
   const markerEl = {
      getBoundingClientRect: () => ({ left: 100, top: 10, width: 20, height: 20, bottom: 30 }),
   };

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.ok(Number.parseFloat(tooltipEl.style.top) >= 12);
});


test('Test_PositionTooltip_TestMapTopScrolledOff_ExpectTopInsideScreen', () => {
   const tooltipEl = {
      style: {},
      offsetParent: null,
      parentElement: {
         getBoundingClientRect: () => ({ left: 0, top: -300, width: 400, height: 1000 }),
      },
      getBoundingClientRect: () => ({ width: 100, height: 200, left: 0, top: 0, bottom: 200 }),
   };
   const markerEl = {
      getBoundingClientRect: () => ({ left: 100, top: 50, width: 20, height: 20, bottom: 70 }),
   };

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.parentElement);

   assert.equal(tooltipEl.style.top, '382px');
});
