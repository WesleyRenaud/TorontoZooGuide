import assert from 'node:assert/strict';
import test from 'node:test';

import { MapStageController } from '../../../scripts/map/mapStageController.js';
import { MapViewControls } from '../../../scripts/map/mapViewControls.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_Bind_TestButtonsActivated_ExpectZoomResetAndDirectionalPan', ({ mock }) => {
   mock.method(MapStageController, 'fit', () => ({ left: -12, top: 0 }));
   const buttons = ['zoomIn', 'zoomOut', 'reset', 'left', 'up', 'down', 'right'].map((action) => {
      const button = document.createElement('button');
      button.dataset.mapAction = action;
      return button;
   });
   const controls = { hidden: true, querySelectorAll: () => buttons };
   const viewport = { clientWidth: 400, clientHeight: 200 };
   const panzoom = {
      zoomIn: mock.fn(),
      zoomOut: mock.fn(),
      reset: mock.fn(),
      pan: mock.fn(),
      getPan: () => ({ x: 10, y: 20 }),
      getScale: () => 2,
   };

   MapViewControls.bind(controls, viewport, panzoom);
   for (const button of buttons) button.click();

   assert.equal(controls.hidden, false);
   assert.deepEqual(panzoom.zoomIn.mock.calls[0].arguments, [{ animate: false }]);
   assert.deepEqual(panzoom.zoomOut.mock.calls[0].arguments, [{ animate: false }]);
   assert.deepEqual(panzoom.reset.mock.calls[0].arguments, [{ startX: -12, startY: 0, animate: false }]);
   assert.deepEqual(panzoom.pan.mock.calls.map(({ arguments: args }) => args), [
      [60, 20, { animate: false }],
      [10, 45, { animate: false }],
      [10, -5, { animate: false }],
      [-40, 20, { animate: false }],
   ]);
});


test('Test_Bind_TestToolbarArrows_ExpectFocusWrapsWithoutActivating', ({ mock }) => {
   const buttons = ['zoomIn', 'zoomOut', 'reset'].map((action) => {
      const button = document.createElement('button');
      button.dataset.mapAction = action;
      button.focus = mock.fn(() => button.listeners.focus());
      return button;
   });
   const controls = { querySelectorAll: () => buttons };
   const panzoom = { zoomIn: mock.fn(), zoomOut: mock.fn(), reset: mock.fn() };
   const preventDefault = mock.fn();
   const stopPropagation = mock.fn();
   const [first, second, last] = buttons;
   MapViewControls.bind(controls, {}, panzoom);
   assert.deepEqual(buttons.map(button => button.tabIndex), [0, -1, -1]);

   first.listeners.keydown({ key: 'ArrowLeft', preventDefault, stopPropagation });
   assert.deepEqual(buttons.map(button => button.tabIndex), [-1, -1, 0]);
   last.listeners.keydown({ key: 'ArrowRight', preventDefault, stopPropagation });
   first.listeners.keydown({ key: 'ArrowRight', preventDefault, stopPropagation });
   second.listeners.keydown({ key: 'Tab', preventDefault, stopPropagation });

   assert.deepEqual(buttons.map(button => button.tabIndex), [-1, 0, -1]);
   assert.equal(second.focus.mock.callCount(), 1);
   assert.equal(preventDefault.mock.callCount(), 3);
   assert.equal(stopPropagation.mock.callCount(), 3);
   assert.equal(panzoom.zoomIn.mock.callCount(), 0);
   assert.equal(panzoom.zoomOut.mock.callCount(), 0);
   assert.equal(panzoom.reset.mock.callCount(), 0);
});
