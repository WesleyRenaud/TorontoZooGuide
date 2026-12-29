import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { GlobalListener } from '../../../scripts/tooltips/globalListener.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const AFRICAN_LION = TestPlaces.animals.AFRICAN_LION;

installDomTestHooks();


function _createApi(overrides = {}) {
   return GlobalListener.createTooltipGlobalListeners({
      tooltipEl: {
         contains: (target) => target?.inTooltip === true,
      },
      isOpen: () => true,
      close: () => {},
      step: () => {},
      getItemAtIndex: () => null,
      onAnimalCardClick: () => {},
      ...overrides,
   });
}


function _captureDocumentListeners() {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };

   return {
      listeners,
      restore() {
         document.addEventListener = originalAdd;
      },
   };
}


function _buttonRoleSpeciesLink(speciesLink) {
   return {
      ...speciesLink,
      getAttribute: (name) => (name === 'role' ? 'button' : null),
   };
}

function _speciesKeyEvent(key, { inTooltip = true } = {}) {
   const speciesLink = _buttonRoleSpeciesLink({ dataset: { index: '0' }, inTooltip });

   return {
      key,
      target: {
         closest: (selector) => (selector === '.species-link' ? speciesLink : null),
      },
      defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() {},
   };
}


test('Test_CreateTooltipGlobalListeners_TestInstall_ExpectHandlers', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };
   document.removeEventListener = (type) => {
      listeners[type] = null;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      document.removeEventListener = originalRemove;
   });

   const api = _createApi();
   api.install();
   api.install();

   assert.ok(listeners.click);
   assert.ok(listeners.keydown);
});


test('Test_CreateTooltipGlobalListeners_TestAnchorSpeciesLink_ExpectNoWindowOpen', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const originalOpen = window.open;
   const opens = [];
   const stops = [];
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };
   window.open = (...args) => {
      opens.push(args);
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      window.open = originalOpen;
   });

   const api = _createApi();
   api.install();
   listeners.click({
      target: {
         closest: (selector) => (selector === '.species-link'
            ? { dataset: {}, tagName: 'A' }
            : null),
      },
      stopPropagation() {
         stops.push(true);
      },
   });

   assert.deepEqual(opens, []);
   assert.equal(stops.length, Position.SECOND);
});


test('Test_CreateTooltipGlobalListeners_TestEnterOnAnchorSpeciesLink_ExpectNotHandled', () => {
   const captured = _captureDocumentListeners();
   const clicked = [];
   const anchorLink = { dataset: { index: '0' }, inTooltip: true, tagName: 'A' };
   const enterEvent = {
      key: 'Enter',
      target: {
         closest: (selector) => (selector === '.species-link' ? anchorLink : null),
      },
      defaultPrevented: false,
      preventDefault() { this.defaultPrevented = true; },
      stopPropagation() {},
   };

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({
      getItemAtIndex: () => ({ species: AFRICAN_LION }),
      onAnimalCardClick: (value) => clicked.push(value),
   });
   api.install();
   captured.listeners.keydown(enterEvent);

   assert.equal(enterEvent.defaultPrevented, false);
   assert.deepEqual(clicked, []);
});


test('Test_CreateTooltipGlobalListeners_TestSpeciesLink_ExpectAnimalClick', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const animalClicks = [];
   const tiger = { species: TestPlaces.animals.AMUR_TIGER };
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
   });

   const api = _createApi({
      getItemAtIndex: (index) => (index === Position.SECOND ? tiger : null),
      onAnimalCardClick: (item) => {
         animalClicks.push(item);
      },
   });
   api.install();
   listeners.click({
      target: {
         closest: (selector) => (selector === '.species-link'
            ? _buttonRoleSpeciesLink({ dataset: { index: String(Position.SECOND), externalHref: '' } })
            : null),
      },
      stopPropagation() {},
   });

   assert.deepEqual(animalClicks, [tiger]);
});


test('Test_CreateTooltipGlobalListeners_TestOutsideClick_ExpectClose', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const closes = [];
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
   });

   const api = _createApi({
      close: () => {
         closes.push(true);
      },
   });
   api.install();
   listeners.click({
      target: {
         closest: () => null,
         inTooltip: false,
      },
   });

   assert.equal(closes.length, Position.SECOND);
});


test('Test_CreateTooltipGlobalListeners_TestKeys_ExpectCloseAndStep', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const closes = [];
   const steps = [];
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
   });

   const api = _createApi({
      close: () => {
         closes.push(true);
      },
      step: (delta) => {
         steps.push(delta);
      },
   });
   api.install();
   listeners.keydown({ key: 'Escape', preventDefault() {} });
   listeners.keydown({ key: 'ArrowRight', preventDefault() {} });
   listeners.keydown({ key: 'ArrowLeft', preventDefault() {} });

   assert.ok(closes.length >= 1);
   assert.deepEqual(steps, [Position.SECOND, Position.LAST]);
});


test('Test_CreateTooltipGlobalListeners_TestUninstall_ExpectCleared', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const originalRemove = document.removeEventListener;
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };
   document.removeEventListener = (type) => {
      listeners[type] = null;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
      document.removeEventListener = originalRemove;
   });

   const api = _createApi();
   api.install();
   api.uninstall();
   api.uninstall();

   assert.equal(listeners.click, null);
   assert.equal(listeners.keydown, null);
});


test('Test_CreateTooltipGlobalListeners_TestClosedState_ExpectNoClose', () => {
   const listeners = { click: null, keydown: null };
   const originalAdd = document.addEventListener;
   const closes = [];
   const steps = [];
   document.addEventListener = (type, handler) => {
      listeners[type] = handler;
   };

   using cleanup = deferCleanup(() => {
      document.addEventListener = originalAdd;
   });

   const api = _createApi({
      tooltipEl: { contains: () => false },
      isOpen: () => false,
      close: () => {
         closes.push(true);
      },
      step: (delta) => {
         steps.push(delta);
      },
   });
   api.install();
   listeners.click({
      target: { closest: () => null },
   });
   listeners.keydown({ key: 'Escape', preventDefault() {} });
   listeners.keydown({ key: 'ArrowRight', preventDefault() {} });

   assert.deepEqual(closes, []);
   assert.deepEqual(steps, []);
});


test('Test_CreateTooltipGlobalListeners_TestEnterOnSpeciesLink_ExpectActivated', () => {
   const captured = _captureDocumentListeners();
   const item = { type: 'animal', species: AFRICAN_LION };
   const clicked = [];

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({
      getItemAtIndex: () => item,
      onAnimalCardClick: (value) => clicked.push(value),
   });
   api.install();
   const enterEvent = _speciesKeyEvent('Enter');
   captured.listeners.keydown(enterEvent);
   captured.listeners.keydown(_speciesKeyEvent(' '));

   assert.equal(enterEvent.defaultPrevented, true);
   assert.deepEqual(clicked, [item, item]);
});


test('Test_CreateTooltipGlobalListeners_TestEnterOutsideTooltip_ExpectIgnored', () => {
   const captured = _captureDocumentListeners();
   const clicked = [];
   let closes = 0;

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({
      getItemAtIndex: () => ({ type: 'animal' }),
      onAnimalCardClick: (value) => clicked.push(value),
      close: () => { closes += 1; },
   });
   api.install();
   const event = _speciesKeyEvent('Enter', { inTooltip: false });
   captured.listeners.keydown(event);

   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(clicked, []);
   assert.equal(closes, 0);
});


test('Test_CreateTooltipGlobalListeners_TestKeyboardSuspended_ExpectKeysIgnored', () => {
   const captured = _captureDocumentListeners();
   const steps = [];
   const clicked = [];
   let closes = 0;

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({
      isKeyboardSuspended: () => true,
      step: (delta) => steps.push(delta),
      close: () => { closes += 1; },
      getItemAtIndex: () => ({ type: 'animal' }),
      onAnimalCardClick: (value) => clicked.push(value),
   });
   api.install();
   const escapeEvent = { key: 'Escape', preventDefault() { this.defaultPrevented = true; } };
   const arrowEvent = { key: 'ArrowRight', preventDefault() { this.defaultPrevented = true; } };
   captured.listeners.keydown(escapeEvent);
   captured.listeners.keydown(arrowEvent);
   captured.listeners.keydown({ ...arrowEvent, key: 'ArrowLeft' });
   captured.listeners.keydown(_speciesKeyEvent('Enter'));

   assert.equal(closes, 0);
   assert.deepEqual(steps, []);
   assert.deepEqual(clicked, []);
   assert.equal(escapeEvent.defaultPrevented, undefined);
   assert.equal(arrowEvent.defaultPrevented, undefined);
});


test('Test_CreateTooltipGlobalListeners_TestDefaultPreventedEscape_ExpectNotClosed', () => {
   const captured = _captureDocumentListeners();
   let closes = 0;

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({ close: () => { closes += 1; } });
   api.install();
   captured.listeners.keydown({ key: 'Escape', defaultPrevented: true, preventDefault() {} });

   assert.equal(closes, 0);
});


test('Test_CreateTooltipGlobalListeners_TestKeyboardNotSuspended_ExpectEscapeCloses', () => {
   const captured = _captureDocumentListeners();
   let closes = 0;

   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   const api = _createApi({
      isKeyboardSuspended: () => false,
      close: () => { closes += 1; },
   });
   api.install();
   captured.listeners.keydown({ key: 'Escape', preventDefault() {} });

   assert.equal(closes, 1);
});


test('Test_CreateTooltipGlobalListeners_TestMapDragAndClicks_ExpectOnlyMouseDragKeepsOpen', () => {
   const captured = _captureDocumentListeners();
   using cleanup = deferCleanup(() => {
      captured.restore();
   });

   let closes = 0;
   const api = _createApi({ close: () => { closes += 1; } });
   api.install();

   const map = { closest: (selector) => (selector === '#mapInner' ? map : null) };
   const outside = { closest: () => null };

   function _gesture(target, dx, dy, { pointerType = 'mouse', detail = 1 } = {}) {
      captured.listeners.pointerdown({ target, pointerType, clientX: 100, clientY: 100 });
      captured.listeners.click({ target, detail, clientX: 100 + dx, clientY: 100 + dy });
   }

   _gesture(map, 40, 20);
   assert.equal(closes, 0);

   _gesture(map, 0, 0);
   assert.equal(closes, 1);

   _gesture(map, 2, 1);
   assert.equal(closes, 2);

   _gesture(outside, 40, 20);
   assert.equal(closes, 3);

   _gesture(map, 0, 0, { pointerType: 'touch' });
   assert.equal(closes, 4);

   _gesture(map, 40, 20, { detail: 0 });
   assert.equal(closes, 5);

   _gesture(map, 40, 20);
   captured.listeners.click({ target: map, detail: 1, clientX: 300, clientY: 300 });
   assert.equal(closes, 6);
});
