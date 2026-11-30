import assert from 'node:assert/strict';
import test from 'node:test';

import { DisclosureBinder } from '../../../scripts/shared/disclosureBinder.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _createButton() {
   return document.createElement('button');
}


function _createPanel(id) {
   const panel = document.createElement('div');

   if (id) {
      panel.id = id;
   }

   return panel;
}


function _escapeEvent(overrides = {}) {
   const event = {
      key: DisclosureBinder.ESCAPE_KEY,
      defaultPrevented: false,
      preventDefault() {
         event.defaultPrevented = true;
      },
      ...overrides,
   };

   return event;
}


test('Test_SyncExpanded_TestOpenAndClosed_ExpectExpandedAttribute', () => {
   const button = _createButton();

   DisclosureBinder.syncExpanded(button, true);
   const opened = button.getAttribute('aria-expanded');
   DisclosureBinder.syncExpanded(button, false);
   const closed = button.getAttribute('aria-expanded');

   assert.equal(opened, DisclosureBinder.EXPANDED_TRUE);
   assert.equal(closed, DisclosureBinder.EXPANDED_FALSE);
});


test('Test_ConnectControls_TestMissingPanelId_ExpectNoAttribute', () => {
   const button = _createButton();
   const panel = _createPanel();

   DisclosureBinder.connectControls(button, panel);

   assert.equal(button.getAttribute('aria-controls'), null);
});


test('Test_ConnectControls_TestPanelId_ExpectControlsAttribute', () => {
   const button = _createButton();
   const panelId = 'typeFilterDropdown';
   const panel = _createPanel(panelId);

   DisclosureBinder.connectControls(button, panel);

   assert.equal(button.getAttribute('aria-controls'), panelId);
});


test('Test_IsEscapeKey_TestEscapeAndOther_ExpectMatch', () => {
   const escape = DisclosureBinder.isEscapeKey(_escapeEvent());
   const other = DisclosureBinder.isEscapeKey({ key: 'Tab' });

   assert.equal(escape, true);
   assert.equal(other, false);
});


test('Test_IsFocusWithin_TestMissingActiveElement_ExpectFalse', () => {
   const container = document.createElement('div');
   document.activeElement = null;

   const isWithin = DisclosureBinder.isFocusWithin(container);

   assert.equal(isWithin, false);
});


test('Test_IsFocusWithin_TestContainerIsActive_ExpectTrue', () => {
   const container = document.createElement('div');
   document.activeElement = container;

   const isWithin = DisclosureBinder.isFocusWithin(container);

   assert.equal(isWithin, true);
});


test('Test_IsFocusWithin_TestChildAndOutside_ExpectOnlyChild', () => {
   const container = document.createElement('div');
   const child = _createButton();
   const outside = _createButton();
   container.append(child);
   document.activeElement = child;
   const childFocus = DisclosureBinder.isFocusWithin(container);
   document.activeElement = outside;
   const outsideFocus = DisclosureBinder.isFocusWithin(container);

   assert.equal(childFocus, true);
   assert.equal(outsideFocus, false);
});


test('Test_IsFocusLost_TestActiveElementCases_ExpectLostWhenEmptyOrBody', () => {
   const button = _createButton();
   document.documentElement = document.createElement('html');
   document.activeElement = null;
   const missing = DisclosureBinder.isFocusLost();
   document.activeElement = document.body;
   const body = DisclosureBinder.isFocusLost();
   document.activeElement = document.documentElement;
   const root = DisclosureBinder.isFocusLost();
   document.activeElement = button;
   const control = DisclosureBinder.isFocusLost();

   assert.equal(missing, true);
   assert.equal(body, true);
   assert.equal(root, true);
   assert.equal(control, false);
});


test('Test_ShouldHandleEscape_TestIgnoredCases_ExpectFalse', () => {
   const container = document.createElement('div');
   const button = _createButton();
   container.append(button);
   document.activeElement = button;

   const otherKey = DisclosureBinder.shouldHandleEscape({ key: 'Tab' }, container);
   const prevented = DisclosureBinder.shouldHandleEscape(
      _escapeEvent({ defaultPrevented: true }),
      container
   );

   assert.equal(otherKey, false);
   assert.equal(prevented, false);
});


test('Test_ShouldHandleEscape_TestFocusWithin_ExpectTrue', () => {
   const container = document.createElement('div');
   const button = _createButton();
   container.append(button);
   document.activeElement = button;

   const shouldHandle = DisclosureBinder.shouldHandleEscape(_escapeEvent(), container);

   assert.equal(shouldHandle, true);
});


test('Test_ShouldHandleEscape_TestFocusLost_ExpectTrue', () => {
   const container = document.createElement('div');
   document.activeElement = document.body;

   const shouldHandle = DisclosureBinder.shouldHandleEscape(_escapeEvent(), container);

   assert.equal(shouldHandle, true);
});


test('Test_ShouldHandleEscape_TestFocusElsewhere_ExpectFalse', () => {
   const container = document.createElement('div');
   const outside = _createButton();
   document.activeElement = outside;

   const shouldHandle = DisclosureBinder.shouldHandleEscape(_escapeEvent(), container);

   assert.equal(shouldHandle, false);
});


test('Test_RestoreFocus_TestButton_ExpectFocusCalled', () => {
   const button = _createButton();
   const focusCalls = [];
   button.focus = () => {
      focusCalls.push(true);
   };

   DisclosureBinder.restoreFocus(button);

   assert.deepEqual(focusCalls, [true]);
});
