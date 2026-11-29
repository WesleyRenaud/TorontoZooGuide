import assert from 'node:assert/strict';
import test from 'node:test';

import { OpeningScheduleOverlapDialogBuilder } from '../../../../scripts/consoleOperations/forms/openingScheduleOverlapDialogBuilder.js';
import { OpeningScheduleOverlapFragment } from '../../../../scripts/consoleOperations/forms/openingScheduleOverlapFragment.js';
import { ItineraryPanelFragment } from '../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { OpeningScheduleOverlapResolution } from '../../../../scripts/shared/enums/openingScheduleOverlapResolution.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../helpers/domTestSetup.mjs';

installDomTestHooks();

function _installDialogStubs() {
   const originalCreate = OpeningScheduleOverlapDialogBuilder.createDialogLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const buttons = {
      cancel: document.createElement('button'),
      replace: document.createElement('button'),
      trim: document.createElement('button'),
   };

   OpeningScheduleOverlapDialogBuilder.createDialogLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttons,
   });
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => {},
      dismiss: () => {},
   });

   return {
      buttons,
      restore() {
         OpeningScheduleOverlapDialogBuilder.createDialogLayout = originalCreate;
         ItineraryPanelFragment.mountDismissablePopup = originalMount;
      },
   };
}


test('Test_ShowOpeningScheduleOverlapDialog_TestReplace_ExpectReplaceResolution', async () => {
   const stubs = _installDialogStubs();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const replacePromise = OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog();
   stubs.buttons.replace.listeners.click();

   const resolution = await replacePromise;

   assert.equal(resolution, OpeningScheduleOverlapResolution.REPLACE);
});


test('Test_ShowOpeningScheduleOverlapDialog_TestTrim_ExpectTrimResolution', async () => {
   const stubs = _installDialogStubs();

   using cleanup = deferCleanup(() => {
      stubs.restore();
   });

   const trimPromise = OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog();
   stubs.buttons.trim.listeners.click();

   const resolution = await trimPromise;

   assert.equal(resolution, OpeningScheduleOverlapResolution.TRIM);
});


test('Test_ShowOpeningScheduleOverlapDialog_TestDismiss_ExpectNull', async () => {
   const originalCreate = OpeningScheduleOverlapDialogBuilder.createDialogLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   let onDismiss;

   OpeningScheduleOverlapDialogBuilder.createDialogLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttons: {
         cancel: document.createElement('button'),
         replace: document.createElement('button'),
         trim: document.createElement('button'),
      },
   });
   ItineraryPanelFragment.mountDismissablePopup = (args) => {
      onDismiss = args.onDismiss;
      return {
         close: () => {},
         dismiss: () => args.onDismiss(),
      };
   };

   using cleanup = deferCleanup(() => {
      OpeningScheduleOverlapDialogBuilder.createDialogLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
   });

   const promise = OpeningScheduleOverlapFragment.showOpeningScheduleOverlapDialog();
   onDismiss();

   const resolution = await promise;

   assert.equal(resolution, null);
});
