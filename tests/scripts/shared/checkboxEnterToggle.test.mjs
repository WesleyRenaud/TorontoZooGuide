import assert from 'node:assert/strict';
import test from 'node:test';

import { CheckboxEnterToggle } from '../../../scripts/shared/checkboxEnterToggle.js';
import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createInput(type = 'checkbox') {
   const input = document.createElement('input');
   input.type = type;
   input.clicks = 0;
   input.click = () => {
      input.clicks += 1;
   };
   return input;
}


function _createEvent(target, overrides = {}) {
   const event = {
      key: 'Enter',
      target,
      repeat: false,
      defaultPrevented: false,
      altKey: false,
      ctrlKey: false,
      metaKey: false,
      shiftKey: false,
      prevented: 0,
      preventDefault() {
         event.prevented += 1;
      },
      ...overrides,
   };
   return event;
}


function _createDocument() {
   const listeners = [];
   return {
      listeners,
      addEventListener(eventName, handler) {
         listeners.push({ eventName, handler });
      },
   };
}



test('Test_Bind_TestMissingDocument_ExpectNoThrow', () => {
   assert.doesNotThrow(() => {
      CheckboxEnterToggle.bind(null);
      CheckboxEnterToggle.bind(undefined);
      CheckboxEnterToggle.bind({});
   });
});


test('Test_Bind_TestDefaultDocument_ExpectKeydownListenerAdded', () => {
   const listeners = [];
   document.addEventListener = (eventName, handler) => {
      listeners.push({ eventName, handler });
   };

   CheckboxEnterToggle.bind();

   assert.equal(listeners.length, 1);
   assert.equal(listeners[0].eventName, CheckboxEnterToggle.KEYDOWN_EVENT);
});


test('Test_Bind_TestBoundTwice_ExpectSingleListener', () => {
   const doc = _createDocument();

   CheckboxEnterToggle.bind(doc);
   CheckboxEnterToggle.bind(doc);

   assert.equal(doc.listeners.length, 1);
});


test('Test_Bind_TestListenerEnterOnCheckbox_ExpectToggled', () => {
   const doc = _createDocument();
   const checkbox = _createInput();
   const event = _createEvent(checkbox);

   CheckboxEnterToggle.bind(doc);
   doc.listeners[0].handler(event);

   assert.equal(checkbox.clicks, 1);
   assert.equal(event.prevented, 1);
});


test('Test_HandleKeydown_TestEnterOnCheckbox_ExpectPreventDefaultAndClick', () => {
   const checkbox = _createInput();
   const event = _createEvent(checkbox);

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(checkbox.clicks, 1);
   assert.equal(event.prevented, 1);
});


test('Test_HandleKeydown_TestSpaceKey_ExpectIgnored', () => {
   const checkbox = _createInput();
   const event = _createEvent(checkbox, { key: ' ' });

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(checkbox.clicks, 0);
   assert.equal(event.prevented, 0);
});


test('Test_HandleKeydown_TestRepeatedEnter_ExpectIgnored', () => {
   const checkbox = _createInput();
   const event = _createEvent(checkbox, { repeat: true });

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(checkbox.clicks, 0);
   assert.equal(event.prevented, 0);
});


test('Test_HandleKeydown_TestDefaultPrevented_ExpectIgnored', () => {
   const checkbox = _createInput();
   const event = _createEvent(checkbox, { defaultPrevented: true });

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(checkbox.clicks, 0);
   assert.equal(event.prevented, 0);
});


test('Test_HandleKeydown_TestModifierKeys_ExpectIgnored', () => {
   for (const modifier of ['altKey', 'ctrlKey', 'metaKey', 'shiftKey']) {
      const checkbox = _createInput();
      const event = _createEvent(checkbox, { [modifier]: true });

      CheckboxEnterToggle.handleKeydown(event);

      assert.equal(checkbox.clicks, 0);
      assert.equal(event.prevented, 0);
   }
});


test('Test_HandleKeydown_TestNonCheckboxInput_ExpectIgnored', () => {
   const input = _createInput('text');
   const event = _createEvent(input);

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(input.clicks, 0);
   assert.equal(event.prevented, 0);
});


test('Test_HandleKeydown_TestNonInputTarget_ExpectIgnored', () => {
   const button = document.createElement('button');
   const event = _createEvent(button);

   assert.doesNotThrow(() => {
      CheckboxEnterToggle.handleKeydown(event);
      CheckboxEnterToggle.handleKeydown(_createEvent(null));
      CheckboxEnterToggle.handleKeydown(_createEvent(undefined));
   });
   assert.equal(event.prevented, 0);
});


test('Test_HandleKeydown_TestDisabledCheckbox_ExpectIgnored', () => {
   const checkbox = _createInput();
   checkbox.disabled = true;
   const event = _createEvent(checkbox);

   CheckboxEnterToggle.handleKeydown(event);

   assert.equal(checkbox.clicks, 0);
   assert.equal(event.prevented, 0);
});


test('Test_PointerFocusMarkerBindTextInputs_TestCalled_ExpectCheckboxEnterBound', () => {
   const listeners = [];
   document.addEventListener = (eventName, handler) => {
      listeners.push({ eventName, handler });
   };

   PointerFocusMarker.bindTextInputs(document);

   const keydownListeners = listeners.filter(({ eventName }) => eventName === 'keydown');
   const checkbox = _createInput();
   const event = _createEvent(checkbox);
   keydownListeners.forEach(({ handler }) => handler(event));

   assert.equal(keydownListeners.length, 1);
   assert.equal(checkbox.clicks, 1);
});
