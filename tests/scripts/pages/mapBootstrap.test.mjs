import assert from 'node:assert/strict';
import test from 'node:test';

import { LikelihoodColors } from '../../../scripts/likelihood/likelihoodColors.js';
import { MapBootstrap } from '../../../scripts/pages/mapBootstrap.js';
import { MapPageBootstrap } from '../../../scripts/pages/mapPageBootstrap.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { ServiceWorkerRegistration } from '../../../scripts/offline/serviceWorkerRegistration.js';
import { PageNavigator } from '../../../scripts/shared/pageNavigator.js';
import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { ExploreMenuCollapse } from '../../../scripts/map/exploreMenuCollapse.js';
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


test('Test_InitMapPage_TestInitialLoadFailsThenReconnects_ExpectCompletesInit', async (t) => {
   const originalBindText = PointerFocusMarker.bindTextInputs;
   const originalBindNav = PageNavigator.bind;
   const originalRegister = ServiceWorkerRegistration.register;
   const originalBindExplore = ExploreMenuCollapse.bind;
   const originalGetElements = MapPageBootstrap.getMapPageElements;
   const originalHasElements = MapPageBootstrap.hasRequiredMapPageElements;
   const originalInitRuntime = MapBootstrap.initMapRuntime;

   let attempts = 0;
   let initialized = false;

   PointerFocusMarker.bindTextInputs = () => {};
   PageNavigator.bind = () => {};
   ServiceWorkerRegistration.register = () => {};
   ExploreMenuCollapse.bind = () => {};
   MapPageBootstrap.getMapPageElements = () => ({ mapPreset: {} });
   MapPageBootstrap.hasRequiredMapPageElements = () => true;
   MapBootstrap.initMapRuntime = async () => {
      attempts += 1;
      if (attempts === 1) {
         throw new TypeError('Failed to fetch');
      }
      initialized = true;
   };

   t.after(() => {
      PointerFocusMarker.bindTextInputs = originalBindText;
      PageNavigator.bind = originalBindNav;
      ServiceWorkerRegistration.register = originalRegister;
      ExploreMenuCollapse.bind = originalBindExplore;
      MapPageBootstrap.getMapPageElements = originalGetElements;
      MapPageBootstrap.hasRequiredMapPageElements = originalHasElements;
      MapBootstrap.initMapRuntime = originalInitRuntime;
      OfflineRecovery.retryPending();
   });

   await MapBootstrap.initMapPage();

   assert.equal(attempts, 1);
   assert.equal(initialized, false);

   OfflineRecovery.retryPending();
   await Promise.resolve();

   assert.equal(attempts, 2);
   assert.equal(initialized, true);
});
