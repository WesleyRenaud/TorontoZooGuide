import assert from 'node:assert/strict';
import test from 'node:test';

import { LikelihoodColors } from '../../../scripts/likelihood/likelihoodColors.js';
import { MapBootstrap } from '../../../scripts/pages/mapBootstrap.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';


installDomTestHooks();


function _appendPinKeyFixture({ animalsChecked }) {
   const pinKey = document.createElement('aside');
   pinKey.className = 'map-pin-key';

   const dropdown = document.createElement('div');
   dropdown.id = 'typeFilterDropdown';

   const animalsCheckbox = document.createElement('input');
   animalsCheckbox.setAttribute('value', 'animal');
   animalsCheckbox.checked = animalsChecked;
   dropdown.appendChild(animalsCheckbox);

   document.body.append(pinKey, dropdown);

   return { pinKey, animalsCheckbox };
}


test('Test_PaintPinKey_TestBar_ExpectScaleGradient', () => {
   const bar = document.createElement('span');
   bar.className = 'map-pin-key-bar';
   document.body.appendChild(bar);

   MapBootstrap.paintPinKey();

   assert.equal(bar.style.backgroundImage, LikelihoodColors.toGradient());
});


test('Test_PaintPinKey_TestMissingBar_ExpectLeavesPageAlone', () => {
   MapBootstrap.paintPinKey();

   assert.equal(document.querySelector('.map-pin-key-bar'), null);
});


test('Test_BindPinKeyVisibility_TestAnimalsChecked_ExpectPinKeyShown', () => {
   const { pinKey } = _appendPinKeyFixture({ animalsChecked: true });

   MapBootstrap.bindPinKeyVisibility();

   assert.equal(pinKey.hidden, false);
});


test('Test_BindPinKeyVisibility_TestAnimalsUnchecked_ExpectPinKeyHidden', () => {
   const { pinKey } = _appendPinKeyFixture({ animalsChecked: false });

   MapBootstrap.bindPinKeyVisibility();

   assert.equal(pinKey.hidden, true);
});


test('Test_BindPinKeyVisibility_TestAnimalsToggled_ExpectPinKeyFollowsCheckbox', () => {
   const { pinKey, animalsCheckbox } = _appendPinKeyFixture({ animalsChecked: true });

   MapBootstrap.bindPinKeyVisibility();

   animalsCheckbox.checked = false;
   animalsCheckbox.dispatchEvent({ type: 'change' });

   assert.equal(pinKey.hidden, true);

   animalsCheckbox.checked = true;
   animalsCheckbox.dispatchEvent({ type: 'change' });

   assert.equal(pinKey.hidden, false);
});


test('Test_BindPinKeyVisibility_TestMissingAnimalsCheckbox_ExpectPinKeyShown', () => {
   const pinKey = document.createElement('aside');
   pinKey.className = 'map-pin-key';
   document.body.appendChild(pinKey);

   MapBootstrap.bindPinKeyVisibility();

   assert.equal(pinKey.hidden, false);
});
