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
   delete globalThis.getComputedStyle;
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


test('Test_PositionTooltip_TestMarkerNearRightEdgeWithoutGapRoom_ExpectOriginalClampedPlacement', () => {
   const parent = { left: 0, top: 0, right: 450, bottom: 300, width: 450, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 120, top: 150, right: 123, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '12px');
});


test('Test_PositionTooltip_TestMarkerNearLeftEdgeWithoutGapRoom_ExpectPopupMarginFromRightEdge', () => {
   const parent = { left: 0, top: 0, right: 450, bottom: 300, width: 450, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 322, top: 150, right: 325, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '120px');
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


test('Test_PositionTooltip_TestMapScrolledAboveScreen_ExpectBesidePopupInsideScreen', () => {
   const parent = { left: 0, top: -250, width: 667, height: 571 };
   const mapInner = { left: 0, top: -113, right: 667, bottom: 321, width: 667, height: 434 };
   const tooltipEl = _makeTooltip({ width: 318, height: 338, parent, mapInner });
   const markerEl = _makeMarker({ left: 600, top: 271, right: 608, bottom: 278, width: 8, height: 8 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.top, '262px');
});


test('Test_PositionTooltip_TestMarkerNearLeftEdgeWithMarginRoom_ExpectPopupMarginFromLeftEdge', () => {
   const parent = { left: 0, top: 0, right: 450, bottom: 300, width: 450, height: 300 };
   const tooltipEl = _makeTooltip({ width: 318, height: 371, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 340, top: 150, right: 343, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '12px');
});


test('Test_PositionTooltip_TestMarkerNearRightEdgeWithMarginRoom_ExpectPopupMarginFromRightEdge', () => {
   const parent = { left: 0, top: 0, right: 667, bottom: 600, width: 667, height: 600 };
   const tooltipEl = _makeTooltip({ width: 318, height: 560, parent, mapInner: parent });
   const markerEl = _makeMarker({ left: 330, top: 150, right: 333, bottom: 153, width: 3, height: 3 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.left, '337px');
});


test('Test_PositionTooltip_TestZoomedPage_ExpectPopupAndPointerDividedByZoom', () => {
   const zoom = 2;
   const _rect = (left, top, width, height) => ({
      left: 100 + left * zoom,
      top: 40 + top * zoom,
      right: 100 + (left + width) * zoom,
      bottom: 40 + (top + height) * zoom,
      width: width * zoom,
      height: height * zoom,
   });

   globalThis.getComputedStyle = () => ({ zoom: String(zoom) });
   globalThis.window.innerHeight = 40 + 700 * zoom;

   const cases = [
      { x: 490, y: 340, height: 100, side: 'bottom', popup: ['350px', '234px'], pointer: ['500px', '334px'] },
      { x: 490, y: 340, height: 500, side: 'left', popup: ['516px', '100px'], pointer: ['516px', '350px'] },
      { x: 900, y: 340, height: 500, side: 'right', popup: ['594px', '100px'], pointer: ['894px', '350px'] },
   ];

   for (const c of cases) {
      const tooltipEl = _makeTooltip({ width: 300, height: c.height, parent: _rect(0, 0, 1000, 700) });
      tooltipEl.closest = () => ({});
      tooltipEl.getBoundingClientRect = () => _rect(
         Number.parseFloat(tooltipEl.style.left),
         Number.parseFloat(tooltipEl.style.top),
         300,
         c.height
      );

      PositionFragment.positionTooltip(tooltipEl, _makeMarker(_rect(c.x, c.y, 20, 20)), tooltipEl.mapInner);

      assert.deepEqual({
         side: tooltipEl.dataset.pointer,
         popup: [tooltipEl.style.left, tooltipEl.style.top],
         pointer: [tooltipEl.nextElementSibling.style.left, tooltipEl.nextElementSibling.style.top],
      }, { side: c.side, popup: c.popup, pointer: c.pointer });
   }
});


test('Test_PositionTooltip_TestControlsAboveNarrowMap_ExpectPopupBelowControls', () => {
   const parent = { left: 0, top: 108, right: 375, bottom: 758, width: 375, height: 650 };
   const mapInner = { left: 0, top: 274, right: 375, bottom: 758, width: 375, height: 484 };
   const tooltipEl = _makeTooltip({ width: 318, height: 250, parent, mapInner });
   const markerEl = _makeMarker({ left: 183, top: 465, right: 192, bottom: 473, width: 9, height: 8 });

   PositionFragment.positionTooltip(tooltipEl, markerEl, tooltipEl.mapInner);

   assert.equal(tooltipEl.style.top, '377px');
   assert.equal(tooltipEl.dataset.pointer, 'top');
});


test('Test_RevealTooltip_TestPopupBelowScreen_ExpectPageScrolledToPopup', () => {
   const scrolls = [];
   globalThis.window = {
      innerHeight: 375,
      scrollBy: (x, y) => scrolls.push([x, y]),
   };
   const tooltipEl = { getBoundingClientRect: () => ({ bottom: 483 }) };

   PositionFragment.revealTooltip(tooltipEl);

   assert.deepEqual(scrolls, [[0, 120]]);
});


test('Test_RevealTooltip_TestPopupWithinScreen_ExpectPageUnchanged', () => {
   const scrolls = [];
   globalThis.window = {
      innerHeight: 375,
      scrollBy: (x, y) => scrolls.push([x, y]),
   };
   const tooltipEl = { getBoundingClientRect: () => ({ bottom: 375 }) };

   PositionFragment.revealTooltip(tooltipEl);

   assert.deepEqual(scrolls, []);
});
