import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { NoticeFragment } from '../../../../../scripts/itinerary/panel/components/noticeFragment.js';
import { ItineraryPanelFragment } from '../../../../../scripts/itinerary/panel/components/itineraryPanelFragment.js';
import { Strings } from '../../../../../scripts/strings.js';
import { deferCleanup } from '../../../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../../../helpers/domTestSetup.mjs';

installDomTestHooks();

let originalCreate;
let originalMount;

beforeEach(() => {
   originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   originalMount = ItineraryPanelFragment.mountDismissablePopup;
});

afterEach(() => {
   ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
   ItineraryPanelFragment.mountDismissablePopup = originalMount;
});

const _keyEvent = (key) => ({
   key,
   preventDefault() {},
   stopPropagation() {},
});

function _showNoticeWithStubbedLayout({ closeButton, onClose }) {
   const layout = {
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: { ok: document.createElement('button') },
      closeButton,
   };
   ItineraryPanelFragment.createItineraryPopupLayout = () => layout;
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => {},
   });

   NoticeFragment.showItineraryNoticePopup({
      showCloseButton: closeButton !== null,
      onClose,
   });

   return layout;
}



test('Test_ShowItineraryNoticePopup_TestConfirm_ExpectClose', async () => {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const closes = [];
   const confirms = [];
   const okButton = document.createElement('button');
   const message = 'Hello from the savanna';

   ItineraryPanelFragment.createItineraryPopupLayout = (args) => {
      assert.equal(args.popupClassName, 'tzg-notice');
      assert.equal(args.title, Strings.common.headsUp);
      return {
         root: document.createElement('div'),
         overlay: document.createElement('div'),
         buttonEls: { ok: okButton },
         closeButton: null,
      };
   };
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => { closes.push(true); },
   });

   using cleanup = deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
   });

   NoticeFragment.showItineraryNoticePopup({
      message,
      onConfirm: async () => {
         confirms.push(true);
         return true;
      },
   });
   await okButton.listeners.click();

   assert.deepEqual(confirms, [true]);
   assert.deepEqual(closes, [true]);
});


test('Test_ShowItineraryNoticePopup_TestConfirmError_ExpectEnabled', async () => {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const okButton = document.createElement('button');
   const closeButton = document.createElement('button');
   const errorMessage = 'confirm failed';

   ItineraryPanelFragment.createItineraryPopupLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: { ok: okButton },
      closeButton,
   });
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => {},
   });

   using cleanup = deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
   });

   NoticeFragment.showItineraryNoticePopup({
      message: 'Hello from the savanna',
      showCloseButton: true,
      onConfirm: async () => {
         throw new Error(errorMessage);
      },
      onClose: ({ close }) => {
         close();
      },
   });
   await assert.rejects(() => okButton.listeners.click(), new RegExp(errorMessage));

   assert.equal(okButton.disabled, false);
});


test('Test_ShowItineraryNoticePopup_TestClose_ExpectHandlers', async () => {
   const originalCreate = ItineraryPanelFragment.createItineraryPopupLayout;
   const originalMount = ItineraryPanelFragment.mountDismissablePopup;
   const closes = [];
   const okButton = document.createElement('button');
   const closeButton = document.createElement('button');

   ItineraryPanelFragment.createItineraryPopupLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: { ok: okButton },
      closeButton,
   });
   ItineraryPanelFragment.mountDismissablePopup = () => ({
      close: () => { closes.push(true); },
   });

   using cleanup = deferCleanup(() => {
      ItineraryPanelFragment.createItineraryPopupLayout = originalCreate;
      ItineraryPanelFragment.mountDismissablePopup = originalMount;
   });

   NoticeFragment.showItineraryNoticePopup({
      message: 'Hello from the savanna',
      showCloseButton: true,
      onConfirm: async () => {},
      onClose: ({ close }) => {
         close();
      },
   });
   closeButton.listeners.click();

   assert.deepEqual(closes, [true]);
});


test('Test_ShowItineraryNoticePopup_TestEscapeWithCloseButton_ExpectSameAsCloseButton', () => {
   const closes = [];
   const closeButton = document.createElement('button');
   const { root } = _showNoticeWithStubbedLayout({
      closeButton,
      onClose: () => {
         closes.push(true);
      },
   });

   closeButton.listeners.click();
   root.listeners.keydown(_keyEvent('Escape'));

   assert.deepEqual(closes, [true, true]);
});


test('Test_ShowItineraryNoticePopup_TestOtherKeyWithCloseButton_ExpectNoClose', () => {
   const closes = [];
   const closeButton = document.createElement('button');
   const { root } = _showNoticeWithStubbedLayout({
      closeButton,
      onClose: () => {
         closes.push(true);
      },
   });

   root.listeners.keydown(_keyEvent('Enter'));

   assert.deepEqual(closes, []);
});


test('Test_ShowItineraryNoticePopup_TestNoCloseButton_ExpectNoEscapeHandler', () => {
   const { root } = _showNoticeWithStubbedLayout({
      closeButton: null,
      onClose: null,
   });

   assert.equal(root.listeners.keydown, undefined);
});


test('Test_ShowItineraryNoticePopup_TestDismissOnEscape_ExpectPassedToMount', () => {
   const mountCalls = [];

   ItineraryPanelFragment.createItineraryPopupLayout = () => ({
      root: document.createElement('div'),
      overlay: document.createElement('div'),
      buttonEls: { ok: document.createElement('button') },
      closeButton: null,
   });
   ItineraryPanelFragment.mountDismissablePopup = (config) => {
      mountCalls.push(config);
      return { close: () => {} };
   };

   NoticeFragment.showItineraryNoticePopup({ dismissOnEscape: true });
   NoticeFragment.showItineraryNoticePopup({});

   assert.deepEqual(
      mountCalls.map((config) => config.dismissOnEscape),
      [true, false]
   );
});
