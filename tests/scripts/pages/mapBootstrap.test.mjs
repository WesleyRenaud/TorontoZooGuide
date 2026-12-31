import assert from 'node:assert/strict';
import test from 'node:test';

import { VisitDateResolver } from '../../../scripts/itinerary/visitDateResolver.js';
import { LikelihoodColors } from '../../../scripts/likelihood/likelihoodColors.js';
import { MapBootstrap } from '../../../scripts/pages/mapBootstrap.js';
import { MapPageBootstrap } from '../../../scripts/pages/mapPageBootstrap.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { ServiceWorkerRegistration } from '../../../scripts/offline/serviceWorkerRegistration.js';
import { ExploreFragment } from '../../../scripts/updates/exploreFragment.js';
import { PageNavigator } from '../../../scripts/shared/pageNavigator.js';
import { PointerFocusMarker } from '../../../scripts/shared/pointerFocusMarker.js';
import { ExploreMenuCollapse } from '../../../scripts/map/exploreMenuCollapse.js';
import { LoadInlineZooMapLoader } from '../../../scripts/map/loadInlineZooMapLoader.js';
import { MapFactory } from '../../../scripts/map/mapFactory.js';
import { MapViewControls } from '../../../scripts/map/mapViewControls.js';
import { TransportationRouteControlsController } from '../../../scripts/map/transportationRouteControlsController.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';


const FAILED_TO_FETCH = 'Failed to fetch';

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
         throw new TypeError(FAILED_TO_FETCH);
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


test('Test_InitMapRuntime_TestTransportationRoutesFail_ExpectPageInitializedAndRoutesRetried', async (t) => {
   const originalLoadSvg = LoadInlineZooMapLoader.loadInlineZooMap;
   const originalInitRoutes = TransportationRouteControlsController.initTransportationRouteControls;
   const originalEarliest = VisitDateResolver.resolveEarliestSelectableVisitDateNoon;
   const originalCreateUpdates = ExploreFragment.createExploreUpdates;
   const originalCreateRuntime = MapFactory.createMapRuntime;
   const originalBindControls = MapViewControls.bind;
   const originalInitFilter = MapPageBootstrap.initMapExploreFilter;
   const originalInitSearch = MapPageBootstrap.initMapSearch;
   const originalInitControls = MapPageBootstrap.initMapPageControls;
   const originalInitDeepLink = MapPageBootstrap.initMapDeepLinkFocus;
   const originalTrigger = MapPageBootstrap.triggerInitialMapUpdate;

   const calls = [];
   let routesOffline = true;
   const originalWindow = globalThis.window;
   globalThis.window = { location: { search: '' }, addEventListener() {}, removeEventListener() {} };

   LoadInlineZooMapLoader.loadInlineZooMap = async () => {};
   TransportationRouteControlsController.initTransportationRouteControls = async () => {
      calls.push('routes');
      if (routesOffline) {
         throw new TypeError(FAILED_TO_FETCH);
      }
   };
   VisitDateResolver.resolveEarliestSelectableVisitDateNoon = async () => null;
   ExploreFragment.createExploreUpdates = () => ({});
   MapFactory.createMapRuntime = () => {
      calls.push('runtime');
      return { updater: {}, panzoom: {} };
   };
   MapViewControls.bind = () => {};
   MapPageBootstrap.initMapExploreFilter = () => ({ buildSearchIncludeFlags: () => ({}) });
   MapPageBootstrap.initMapSearch = () => ({});
   MapPageBootstrap.initMapPageControls = () => calls.push('controls');
   MapPageBootstrap.initMapDeepLinkFocus = () => calls.push('deepLink');
   MapPageBootstrap.triggerInitialMapUpdate = () => calls.push('initialUpdate');

   t.after(() => {
      LoadInlineZooMapLoader.loadInlineZooMap = originalLoadSvg;
      TransportationRouteControlsController.initTransportationRouteControls = originalInitRoutes;
      VisitDateResolver.resolveEarliestSelectableVisitDateNoon = originalEarliest;
      ExploreFragment.createExploreUpdates = originalCreateUpdates;
      MapFactory.createMapRuntime = originalCreateRuntime;
      MapViewControls.bind = originalBindControls;
      MapPageBootstrap.initMapExploreFilter = originalInitFilter;
      MapPageBootstrap.initMapSearch = originalInitSearch;
      MapPageBootstrap.initMapPageControls = originalInitControls;
      MapPageBootstrap.initMapDeepLinkFocus = originalInitDeepLink;
      MapPageBootstrap.triggerInitialMapUpdate = originalTrigger;
      globalThis.window = originalWindow;
      OfflineRecovery.retryPending();
   });

   await MapBootstrap.initMapRuntime({ transportationRoutesEl: {}, mapPreset: {} });

   assert.deepEqual(calls, ['routes', 'runtime', 'controls', 'deepLink', 'initialUpdate']);

   routesOffline = false;
   OfflineRecovery.retryPending();
   await Promise.resolve();
   await Promise.resolve();

   assert.deepEqual(calls.slice(-1), ['routes']);
   assert.equal(calls.filter((call) => call === 'runtime').length, 1);
});
