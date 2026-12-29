import assert from 'node:assert/strict';
import test from 'node:test';

import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createSelect() {
   return document.createElement('select');
}


function _createInput(type = 'text') {
   const input = document.createElement('input');
   input.tagName = 'INPUT';
   input.type = type;
   return input;
}


function _bindDocumentListeners() {
   const listeners = {};

   document.addEventListener = (eventName, handler) => {
      listeners[eventName] = handler;
   };
   PointerFocusMarker.pointerFocusedTextInput = null;
   PointerFocusMarker.bindTextInputs(document);

   return listeners;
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


test('Test_BindTextInputs_TestMissingDocument_ExpectNoThrow', () => {
   assert.doesNotThrow(() => {
      PointerFocusMarker.bindTextInputs(null);
      PointerFocusMarker.bindTextInputs({});
   });
});


test('Test_BindTextInputs_TestPointerDownThenFocus_ExpectAttributeKept', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');

   listeners.pointerdown({ target: input });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_BindTextInputs_TestKeyboardFocus_ExpectAttributeCleared', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('search');

   input.setAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE, '');
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_BindTextInputs_TestPointerFocusSettled_ExpectAttributeKept', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');

   listeners.pointerdown({ target: input });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_BindTextInputs_TestFocusOut_ExpectAttributeCleared', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');

   listeners.pointerdown({ target: input });
   listeners.focusin({ target: input });
   listeners.focusout({ target: input });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_BindTextInputs_TestTextareaPointerDown_ExpectAttributeSet', () => {
   const listeners = _bindDocumentListeners();
   const textarea = document.createElement('textarea');
   textarea.tagName = 'TEXTAREA';

   listeners.pointerdown({ target: textarea });

   assert.equal(textarea.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_BindTextInputs_TestCheckboxPointerDown_ExpectAttributeUnset', () => {
   const listeners = _bindDocumentListeners();
   const checkbox = _createInput('checkbox');

   listeners.pointerdown({ target: checkbox });

   assert.equal(checkbox.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_BindTextInputs_TestLabelPointerDown_ExpectLabelledInputMarked', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');
   const label = document.createElement('label');
   label.tagName = 'LABEL';
   label.control = input;
   label.closest = () => label;

   listeners.pointerdown({ target: label });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_BindTextInputs_TestNonInputFocus_ExpectIgnored', () => {
   const listeners = _bindDocumentListeners();
   const button = document.createElement('button');
   button.tagName = 'BUTTON';

   assert.doesNotThrow(() => {
      listeners.pointerdown({ target: button });
      listeners.pointerdown({ target: null });
      listeners.focusin({ target: button });
      listeners.focusout({ target: button });
   });
   assert.equal(button.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_BindTextInputs_TestPointerDownMovesBetweenInputs_ExpectPreviousFocusOutKeepsNextMark', () => {
   const listeners = _bindDocumentListeners();
   const first = _createInput('text');
   const second = _createInput('text');

   listeners.pointerdown({ target: first });
   listeners.focusin({ target: first });
   listeners.pointerdown({ target: second });
   listeners.focusout({ target: first });
   listeners.focusin({ target: second });

   assert.equal(first.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
   assert.equal(second.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), true);
});


test('Test_BindTextInputs_TestFocusOutBeforeFocusIn_ExpectPointerMarkForgotten', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');

   listeners.pointerdown({ target: input });
   listeners.focusout({ target: input });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});


test('Test_BindTextInputs_TestFocusInElsewhereAfterPointerDown_ExpectPointerMarkForgotten', () => {
   const listeners = _bindDocumentListeners();
   const input = _createInput('text');
   const button = document.createElement('button');
   button.tagName = 'BUTTON';

   listeners.pointerdown({ target: input });
   listeners.focusin({ target: button });
   listeners.focusin({ target: input });

   assert.equal(input.hasAttribute(PointerFocusMarker.POINTER_OPENED_ATTRIBUTE), false);
});
