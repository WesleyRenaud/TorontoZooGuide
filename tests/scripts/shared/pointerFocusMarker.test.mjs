import assert from 'node:assert/strict';
import test from 'node:test';

import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createSelect() {
   return document.createElement('select');
}


test('Test_Bind_TestMissingElement_ExpectNoThrow', () => {
   assert.doesNotThrow(() => {
      PointerFocusMarker.bind(null);
      PointerFocusMarker.bind(undefined);
   });
});


test('Test_Bind_TestPointerDown_ExpectAttributeSet', () => {
   const element = _createSelect();

   PointerFocusMarker.bind(element);
   element.listeners.pointerdown();

   assert.equal(element.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_Bind_TestKeydown_ExpectAttributeCleared', () => {
   const element = _createSelect();

   PointerFocusMarker.bind(element);
   element.listeners.pointerdown();
   element.listeners.keydown();

   assert.equal(element.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_Bind_TestBlur_ExpectAttributeCleared', () => {
   const element = _createSelect();

   PointerFocusMarker.bind(element);
   element.listeners.pointerdown();
   element.listeners.blur();

   assert.equal(element.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});
