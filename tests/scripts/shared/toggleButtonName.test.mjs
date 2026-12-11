import assert from 'node:assert/strict';
import test from 'node:test';

import { ToggleButtonName } from '../../../scripts/shared/toggleButtonName.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';

const buttonName = 'Select African Lion';


test('Test_Apply_TestUnpressed_ExpectNameAndPressedFalse', () => {
   const button = createDomNode('button');

   ToggleButtonName.apply(button, buttonName, false);

   assert.equal(button.getAttribute('aria-label'), buttonName);
   assert.equal(button.getAttribute('aria-pressed'), 'false');
});


test('Test_Apply_TestPressed_ExpectNameAndPressedTrue', () => {
   const button = createDomNode('button');

   ToggleButtonName.apply(button, buttonName, true);

   assert.equal(button.getAttribute('aria-label'), buttonName);
   assert.equal(button.getAttribute('aria-pressed'), 'true');
});


test('Test_Apply_TestRepeatedWithSameName_ExpectNameUnchangedAndPressedUpdated', () => {
   const button = createDomNode('button');

   ToggleButtonName.apply(button, buttonName, false);
   ToggleButtonName.apply(button, buttonName, true);

   assert.equal(button.getAttribute('aria-label'), buttonName);
   assert.equal(button.getAttribute('aria-pressed'), 'true');
});
