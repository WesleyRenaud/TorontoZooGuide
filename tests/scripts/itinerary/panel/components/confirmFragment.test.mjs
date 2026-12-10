import assert from 'node:assert/strict';
import test from 'node:test';

import { ConfirmFragment } from '../../../../../scripts/itinerary/panel/components/confirmFragment.js';
import { ConfirmPopupHelper } from '../../../../../scripts/itinerary/panel/components/confirmPopupHelper.js';
import { ItineraryPanelFragment } from '../../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_ShowItineraryConfirmPopup_TestConfirm_ExpectDoNotShowAgain', () => {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const originalBody = ConfirmPopupHelper.createConfirmPopupBody;
   const confirms = [];
   const closes = [];
   const confirmButton = document.createElement('button');
   const doNotShowAgain = true;
   const message = 'Clear this itinerary?';

   ConfirmPopupHelper.createConfirmPopupBody = () => ({
      body: document.createElement('div'),
      checkbox: { checked: doNotShowAgain },
   });
   ItineraryPanelFragment.createItineraryPopupLayout = (args) => {
      assert.equal(args.popupClassName, 'tzg-confirm');
      assert.equal(args.title, Strings.common.headsUp);
      return {
         root: document.createElement('div'),
         overlay: document.createElement('div'),
         buttonEls: {
            cancel: document.createElement('button'),
            confirm: confirmButton,
         },
      };
   };
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => { closes.push(true); },
      dismiss: () => {},
   });

   using cleanup = deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
      ConfirmPopupHelper.createConfirmPopupBody = originalBody;
   });

   ConfirmFragment.showItineraryConfirmPopup({
      message,
      onConfirm: (args) => { confirms.push(args); },
   });
   confirmButton.listeners.click();

   assert.deepEqual(confirms, [{ doNotShowAgain }]);
   assert.deepEqual(closes, [true]);
});


test('Test_ShowItineraryConfirmPopup_TestCancel_ExpectOnCancel', () => {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const originalBody = ConfirmPopupHelper.createConfirmPopupBody;
   const cancels = [];
   const cancelButton = document.createElement('button');
   const message = 'Cancel this change?';

   ConfirmPopupHelper.createConfirmPopupBody = () => document.createElement('div');
   ItineraryPanelFragment.createItineraryPopupLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: {
         cancel: cancelButton,
         confirm: document.createElement('button'),
      },
   });
   ItineraryPanelFragment.mountDismissablePopup = ({ onDismiss }) => ({
      close: () => {},
      dismiss: () => onDismiss?.(),
   });

   using cleanup = deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
      ConfirmPopupHelper.createConfirmPopupBody = originalBody;
   });

   ConfirmFragment.showItineraryConfirmPopup({
      message,
      onCancel: () => { cancels.push(true); },
   });
   cancelButton.listeners.click();

   assert.deepEqual(cancels, [true]);
});


function _mockDismissablePopup(cancelButton, mounted) {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;

   ItineraryPanelFragment.createItineraryPopupLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: {
         cancel: cancelButton,
         confirm: document.createElement('button'),
      },
   });
   ItineraryPanelFragment.mountDismissablePopup = (options) => {
      mounted.options = options;
      return {
         close: () => { mounted.closes.push(true); },
         dismiss: () => {},
      };
   };

   return deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
   });
}


test('Test_ShowItineraryConfirmPopup_TestDismissOptionProvided_ExpectDismissOptionUsed', () => {
   const calls = [];
   const mounted = { options: null, closes: [] };

   using cleanup = _mockDismissablePopup(document.createElement('button'), mounted);

   ConfirmFragment.showItineraryConfirmPopup({
      mountEl: document.body,
      onCancel: () => { calls.push('cancel'); },
      onDismiss: () => { calls.push('dismiss'); },
   });
   mounted.options.onDismiss();

   assert.deepEqual(calls, ['dismiss']);
});


test('Test_ShowItineraryConfirmPopup_TestNoDismissOption_ExpectCancelUsed', () => {
   const calls = [];
   const mounted = { options: null, closes: [] };

   using cleanup = _mockDismissablePopup(document.createElement('button'), mounted);

   ConfirmFragment.showItineraryConfirmPopup({
      mountEl: document.body,
      onCancel: () => { calls.push('cancel'); },
   });
   mounted.options.onDismiss();

   assert.deepEqual(calls, ['cancel']);
});


test('Test_ShowItineraryConfirmPopup_TestCancelButtonWithDismissOption_ExpectCancelUsed', () => {
   const calls = [];
   const mounted = { options: null, closes: [] };
   const cancelButton = document.createElement('button');

   using cleanup = _mockDismissablePopup(cancelButton, mounted);

   ConfirmFragment.showItineraryConfirmPopup({
      mountEl: document.body,
      onCancel: () => { calls.push('cancel'); },
      onDismiss: () => { calls.push('dismiss'); },
   });
   cancelButton.listeners.click();

   assert.deepEqual(calls, ['cancel']);
   assert.deepEqual(mounted.closes, [true]);
});
