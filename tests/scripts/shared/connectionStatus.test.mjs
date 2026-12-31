import assert from 'node:assert/strict';
import { mock, test } from 'node:test';

import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { Strings } from '../../../scripts/strings.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks({
   before: () => {
      mock.timers.enable({ apis: ['setTimeout'] });
   },
   after: () => {
      mock.timers.reset();
      ConnectionStatus.element = null;
      ConnectionStatus.announcement = null;
      ConnectionStatus.timer = null;
      ConnectionStatus.announcementTimer = null;
   },
});


function _installPage({ navTop = null } = {}) {
   const body = document.body;
   body.appendChild = (child) => {
      body.children.push(child);
      return child;
   };
   const originalQuerySelector = document.querySelector;
   document.querySelector = (selector) => (
      selector === 'nav' && navTop !== null
         ? { getBoundingClientRect: () => ({ top: navTop }) }
         : originalQuerySelector(selector)
   );
   globalThis.window = { innerHeight: 667 };

   const created = [];
   const originalCreateElement = document.createElement;
   document.createElement = (tagName) => {
      const element = originalCreateElement(tagName);
      element.style = {};
      element.open = false;
      element.matches = selector => selector === ':popover-open' && element.open;
      element.animation = null;
      element.getAnimations = () => (element.animation ? [element.animation] : []);
      element.showPopover = () => {
         element.open = true;
         element.animation = { currentTime: 0 };
      };
      element.hidePopover = () => {
         element.open = false;
         element.animation = null;
      };
      created.push(element);
      return element;
   };

   return created;
}


test('Test_ReportFailure_TestNavVisible_ExpectToastAboveNav', () => {
   const created = _installPage({ navTop: 613 });

   ConnectionStatus.reportFailure();

   const [toast] = created;
   assert.deepEqual(created, [toast, ConnectionStatus.announcement]);
   assert.equal(toast.className, 'connection-status');
   assert.equal(toast.getAttribute('popover'), 'manual');
   assert.equal(toast.textContent, Strings.common.couldNotReachServer);
   assert.equal(document.body.children.includes(ConnectionStatus.announcement), true);
   assert.equal(ConnectionStatus.announcement.getAttribute('role'), 'status');
   assert.equal(ConnectionStatus.announcement.className, 'sr-only');
   assert.equal(toast.style.bottom, '66px');
   assert.equal(toast.open, true);
   assert.equal(document.body.children.includes(toast), true);
});


test('Test_ReportFailure_TestNoNav_ExpectToastNearBottom', () => {
   const created = _installPage();

   ConnectionStatus.reportFailure();

   assert.equal(created[0].style.bottom, '12px');
});


test('Test_ReportFailure_TestSixSeconds_ExpectHidden', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   mock.timers.tick(5999);
   assert.equal(ConnectionStatus.element.open, true);

   mock.timers.tick(1);
   assert.equal(ConnectionStatus.element.open, false);
});


test('Test_ReportFailure_TestNewFailure_ExpectTimerRestarted', () => {
   const created = _installPage();

   ConnectionStatus.reportFailure();
   mock.timers.tick(4000);
   ConnectionStatus.reportFailure();
   mock.timers.tick(4000);

   assert.equal(created.length, 2);
   assert.equal(ConnectionStatus.element.open, true);

   mock.timers.tick(2000);
   assert.equal(ConnectionStatus.element.open, false);
});


test('Test_ReportFailure_TestRepeatedFailures_ExpectEntranceAnimationRestarted', () => {
   const created = _installPage();

   ConnectionStatus.reportFailure();
   const [toast] = created;
   const animation = toast.animation;

   for (let failure = 0; failure < 2; failure++) {
      animation.currentTime = 200;

      ConnectionStatus.reportFailure();

      assert.equal(animation.currentTime, 0);
      assert.equal(toast.animation, animation);
      assert.deepEqual(document.body.children.filter(child => child.className === 'connection-status'), [toast]);
      assert.equal(ConnectionStatus.element, toast);
      assert.equal(toast.open, true);
   }

   ConnectionStatus.hide();
   ConnectionStatus.reportFailure();

   assert.equal(toast.animation.currentTime, 0);
   assert.deepEqual(document.body.children.filter(child => child.className === 'connection-status'), [toast]);
   assert.equal(toast.open, true);
});


test('Test_ReportFailure_TestRepeatedFailures_ExpectMessageAnnouncedAgain', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   const [status] = document.body.children.filter(child => child.getAttribute('role') === 'status');
   mock.timers.tick(100);
   assert.equal(status.textContent, Strings.common.couldNotReachServer);

   for (let failure = 0; failure < 2; failure++) {
      ConnectionStatus.reportFailure();

      assert.equal(status.textContent, '');
      assert.equal(ConnectionStatus.element.textContent, Strings.common.couldNotReachServer);
      assert.equal(ConnectionStatus.element.open, true);

      mock.timers.tick(100);

      assert.equal(status.textContent, Strings.common.couldNotReachServer);
      assert.deepEqual(document.body.children.filter(child => child.getAttribute('role') === 'status'), [status]);
   }
});


test('Test_Hide_TestVisibleToast_ExpectHiddenAndTimerCleared', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   ConnectionStatus.hide();
   mock.timers.tick(100);

   assert.equal(ConnectionStatus.element.open, false);
   assert.equal(ConnectionStatus.announcement.textContent, '');
});


test('Test_Hide_TestNoFailure_ExpectNoOp', () => {
   ConnectionStatus.hide();

   assert.equal(ConnectionStatus.element, null);
});


test('Test_HoldUntilSuccess_TestFailedFirstMapLoad_ExpectToastStaysUntilRelease', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   ConnectionStatus.holdUntilSuccess();
   mock.timers.tick(6000);

   assert.equal(ConnectionStatus.element.open, true);

   ConnectionStatus.hide();
   assert.equal(ConnectionStatus.element.open, true);

   ConnectionStatus.reportFailure();
   mock.timers.tick(6000);
   assert.equal(ConnectionStatus.element.open, true);

   ConnectionStatus.releaseAfterSuccess();
   assert.equal(ConnectionStatus.element.open, false);

   ConnectionStatus.reportFailure();
   mock.timers.tick(6000);
   assert.equal(ConnectionStatus.element.open, false);
});


test('Test_HoldUntilSuccess_TestToastAlreadyHidden_ExpectToastShownAgain', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   ConnectionStatus.hide();
   assert.equal(ConnectionStatus.element.open, false);

   ConnectionStatus.holdUntilSuccess();
   mock.timers.tick(6000);
   assert.equal(ConnectionStatus.element.open, true);

   ConnectionStatus.releaseAfterSuccess();
   assert.equal(ConnectionStatus.element.open, false);
});
