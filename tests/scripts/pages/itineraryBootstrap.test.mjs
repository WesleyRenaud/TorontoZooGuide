import assert from 'node:assert/strict';
import { test } from 'node:test';

import { ItineraryPanelFragment } from '../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { DayPlannerActionAnnouncer } from '../../../scripts/itinerary/panel/dayPlannerActionAnnouncer.js';
import { ItinerarySettingsController } from '../../../scripts/itinerary/settings/itinerarySettingsController.js';
import { WheelBlocker } from '../../../scripts/itinerary/wizard/wheelBlocker.js';
import { SpeciesFragment } from '../../../scripts/overlays/speciesFragment.js';
import { ItineraryBootstrap } from '../../../scripts/pages/itineraryBootstrap.js';
import { ItineraryPageBootstrap } from '../../../scripts/pages/itineraryPageBootstrap.js';
import { OfflineRecovery } from '../../../scripts/offline/offlineRecovery.js';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks({
   after: () => {
      DayPlannerActionAnnouncer.liveRegion = null;
   },
});


function _findStatusRegions() {
   return document.body.children.filter((child) => child.getAttribute('role') === 'status');
}


test('Test_InitItineraryPage_TestMissingMount_ExpectNoLiveRegion', (t) => {
   const originalGetMount = ItineraryPanelFragment.getItineraryOverlayMountEl;
   ItineraryPanelFragment.getItineraryOverlayMountEl = () => null;
   t.after(() => {
      ItineraryPanelFragment.getItineraryOverlayMountEl = originalGetMount;
   });

   ItineraryBootstrap.initItineraryPage();

   assert.equal(_findStatusRegions().length, 0);
   assert.equal(DayPlannerActionAnnouncer.liveRegion, null);
});


test('Test_InitItineraryPage_TestMountPresent_ExpectEmptyLiveRegionInBody', (t) => {
   const originalGetMount = ItineraryPanelFragment.getItineraryOverlayMountEl;
   const originalInitSpecies = SpeciesFragment.initSpeciesOverlay;
   const originalBlockWheel = WheelBlocker.blockMapWheelWhileWizardOpen;
   const originalCreateOpener = ItineraryPageBootstrap.createWizardOpener;
   const originalBindWizard = ItineraryPageBootstrap.bindWizardEvents;
   const originalBindRefresh = ItineraryPageBootstrap.bindPanelRefreshEvents;
   const originalCreateSettings = ItinerarySettingsController.createItinerarySettingsController;
   const originalInitContent = ItineraryPageBootstrap.initItineraryPageContent;

   ItineraryPanelFragment.getItineraryOverlayMountEl = () => document.createElement('div');
   SpeciesFragment.initSpeciesOverlay = () => {};
   WheelBlocker.blockMapWheelWhileWizardOpen = () => {};
   ItineraryPageBootstrap.createWizardOpener = () => () => {};
   ItineraryPageBootstrap.bindWizardEvents = () => {};
   ItineraryPageBootstrap.bindPanelRefreshEvents = () => {};
   ItinerarySettingsController.createItinerarySettingsController = () => {};
   ItineraryPageBootstrap.initItineraryPageContent = async () => {};
   t.after(() => {
      ItineraryPanelFragment.getItineraryOverlayMountEl = originalGetMount;
      SpeciesFragment.initSpeciesOverlay = originalInitSpecies;
      WheelBlocker.blockMapWheelWhileWizardOpen = originalBlockWheel;
      ItineraryPageBootstrap.createWizardOpener = originalCreateOpener;
      ItineraryPageBootstrap.bindWizardEvents = originalBindWizard;
      ItineraryPageBootstrap.bindPanelRefreshEvents = originalBindRefresh;
      ItinerarySettingsController.createItinerarySettingsController = originalCreateSettings;
      ItineraryPageBootstrap.initItineraryPageContent = originalInitContent;
   });

   ItineraryBootstrap.initItineraryPage();
   const [liveRegion] = _findStatusRegions();

   assert.equal(_findStatusRegions().length, 1);
   assert.equal(liveRegion, DayPlannerActionAnnouncer.liveRegion);
   assert.equal(liveRegion.textContent, '');
   assert.equal(liveRegion.getAttribute('role'), 'status');
   assert.equal(liveRegion.getAttribute('aria-live'), 'polite');
});


test('Test_InitItineraryPageContent_TestInitialRefreshFailsThenReconnects_ExpectRetries', async (t) => {
   const originalInitMap = ItineraryPageBootstrap.initEmbeddedItineraryMap;
   let attempts = 0;
   let completed = false;

   ItineraryPageBootstrap.initEmbeddedItineraryMap = async () => {};

   t.after(() => {
      ItineraryPageBootstrap.initEmbeddedItineraryMap = originalInitMap;
      OfflineRecovery.retryPending();
   });

   const result = await ItineraryPageBootstrap.initItineraryPageContent(async () => {
      attempts += 1;
      if (attempts === 1) {
         throw new TypeError('Failed to fetch');
      }
      completed = true;
   });

   assert.equal(attempts, 1);
   assert.equal(completed, false);

   OfflineRecovery.retryPending();
   await Promise.resolve();

   assert.equal(attempts, 2);
   assert.equal(completed, true);
});
