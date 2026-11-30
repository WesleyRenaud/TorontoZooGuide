import assert from 'node:assert/strict';
import test from 'node:test';

import { MapCenterHelper } from '../../../scripts/focus/mapCenterHelper.js';
import { MarkerKeyboardNavigation } from '../../../scripts/markers/markerKeyboardNavigation.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

function _marker(x, y, focusable = true) {
   const marker = document.createElement('div');
   if (focusable) marker.setAttribute('tabindex', '0');
   marker.offsetLeft = x;
   marker.offsetTop = y;
   marker.matches = () => false;
   marker.getBoundingClientRect = () => ({ left: x, top: y, width: 0, height: 0 });
   marker.focus = (options) => {
      marker.focusOptions = options;
      document.activeElement = marker;
      marker.listeners.focus?.();
   };
   return marker;
}

installDomTestHooks();


test('Test_UpdateTabStop_TestMarkerRerender_ExpectLastFocusedCoordinate', () => {
   const layer = document.createElement('div');
   const viewport = document.createElement('div');
   viewport.getBoundingClientRect = () => ({ left: 0, top: 0, width: 200, height: 200 });
   const west = _marker(50, 100);
   const center = _marker(100, 100);
   const decoration = _marker(100, 100, false);
   const markers = new Map([['west', west], ['center', center], ['decoration', decoration]]);
   const navigation = new MarkerKeyboardNavigation(layer, markers, viewport);

   for (const [key, marker] of markers) navigation.bindMarker(key, marker);
   navigation.updateTabStop(false);

   assert.equal(west.tabIndex, -1);
   assert.equal(center.tabIndex, 0);
   assert.equal(center.getAttribute('aria-describedby'), 'mapMarkerKeyboardHint');
   assert.equal(decoration.hasAttribute('tabindex'), false);

   west.focus();
   const hadFocus = navigation.hasFocus();
   const replacement = _marker(50, 100);
   markers.set('west', replacement);
   navigation.bindMarker('west', replacement);
   navigation.updateTabStop(hadFocus);

   assert.equal(replacement.tabIndex, 0);
   assert.equal(center.tabIndex, -1);
   assert.equal(document.activeElement, replacement);
});


test('Test_HandleKeydown_TestArrowMovesFocus_ExpectNearestMarkerInDirection', ({ mock }) => {
   const layer = document.createElement('div');
   const origin = _marker(100, 100);
   const west = _marker(95, 100);
   const northeast = _marker(104, 78);
   const east = _marker(120, 103);
   const decoration = _marker(101, 100, false);
   const markers = new Map(Object.entries({ origin, west, northeast, east, decoration }));
   const navigation = new MarkerKeyboardNavigation(layer, markers);
   for (const [key, marker] of markers) navigation.bindMarker(key, marker);
   origin.focus();
   const preventDefault = mock.fn();

   layer.listeners.keydown({ key: 'ArrowRight', target: origin, preventDefault });

   assert.equal(preventDefault.mock.callCount(), 1);
   assert.equal(document.activeElement, east);
   assert.deepEqual(east.focusOptions, { preventScroll: true });
   assert.equal(east.tabIndex, 0);
   assert.equal(origin.tabIndex, -1);

   layer.listeners.keydown({ key: 'Tab', target: east, preventDefault });
   assert.equal(preventDefault.mock.callCount(), 1);
});


test('Test_UpdateTabStop_TestNoMarkersRemain_ExpectFocusOnMapRegion', ({ mock }) => {
   const reveal = mock.method(MapCenterHelper, 'revealMarker', () => {});
   const layer = document.createElement('div');
   const viewport = _marker(0, 0, false);
   const marker = _marker(50, 50);
   marker.matches = (selector) => selector === ':focus-visible';
   const markers = new Map([['center', marker]]);
   const panzoom = {};
   const navigation = new MarkerKeyboardNavigation(layer, markers, viewport, panzoom);
   navigation.bindMarker('center', marker);
   marker.focus();
   const hadFocus = navigation.hasFocus();

   markers.clear();
   navigation.updateTabStop(hadFocus);

   assert.deepEqual(reveal.mock.calls[0].arguments, [panzoom, marker, viewport]);
   assert.equal(document.activeElement, viewport);
   assert.deepEqual(viewport.focusOptions, { preventScroll: true });
});
