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
      ConnectionStatus.timer = null;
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
      element.showPopover = () => { element.open = true; };
      element.hidePopover = () => { element.open = false; };
      created.push(element);
      return element;
   };

   return created;
}


test('Test_ReportFailure_TestNavVisible_ExpectToastAboveNav', () => {
   const created = _installPage({ navTop: 613 });

   ConnectionStatus.reportFailure();

   const [toast] = created;
   assert.equal(created.length, 1);
   assert.equal(toast.className, 'connection-status');
   assert.equal(toast.getAttribute('popover'), 'manual');
   assert.equal(toast.getAttribute('role'), 'status');
   assert.equal(toast.textContent, Strings.common.couldNotReachServer);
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

   assert.equal(created.length, 1);
   assert.equal(ConnectionStatus.element.open, true);

   mock.timers.tick(2000);
   assert.equal(ConnectionStatus.element.open, false);
});


test('Test_Hide_TestVisibleToast_ExpectHiddenAndTimerCleared', () => {
   _installPage();

   ConnectionStatus.reportFailure();
   ConnectionStatus.hide();

   assert.equal(ConnectionStatus.element.open, false);
});


test('Test_Hide_TestNoFailure_ExpectNoOp', () => {
   ConnectionStatus.hide();

   assert.equal(ConnectionStatus.element, null);
});
