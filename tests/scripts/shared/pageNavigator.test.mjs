import assert from 'node:assert/strict';
import test from 'node:test';

import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { PageNavigator } from '../../../scripts/shared/pageNavigator.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

const PAGE_ORIGIN = 'https://example.test';
const ANIMALS_URL = 'https://example.test/animals.html';

installDomTestHooks();


function _installPage({ reachable }) {
   const navigations = [];
   const failures = [];
   const fetched = [];
   const clickHandlers = [];
   const originalFetch = globalThis.fetch;
   const originalReportFailure = ConnectionStatus.reportFailure;

   window.location = {
      origin: PAGE_ORIGIN,
      href: 'https://example.test/map.html',
   };
   Object.defineProperty(window.location, 'href', {
      get: () => 'https://example.test/map.html',
      set: (value) => {
         navigations.push(value);
      },
   });
   document.addEventListener = (eventName, handler) => {
      clickHandlers.push(handler);
   };
   globalThis.fetch = async (url) => {
      fetched.push(url);

      if (!reachable) {
         throw new TypeError('Failed to fetch');
      }

      return { ok: true };
   };
   ConnectionStatus.reportFailure = () => {
      failures.push(true);
   };

   const cleanup = deferCleanup(() => {
      globalThis.fetch = originalFetch;
      ConnectionStatus.reportFailure = originalReportFailure;
   });

   PageNavigator.bind();

   return {
      cleanup,
      navigations,
      failures,
      fetched,
      click: (link, overrides = {}) => {
         const event = {
            target: link,
            button: PageNavigator.PRIMARY_BUTTON,
            defaultPrevented: false,
            preventDefault() {
               event.defaultPrevented = true;
            },
            ...overrides,
         };

         clickHandlers.forEach((handler) => handler(event));
         return event;
      },
   };
}


function _createLink(href, attributes = {}) {
   const link = createDomNode('a');
   link.href = href;
   Object.assign(link, attributes);
   return link;
}


async function _settleNavigation() {
   await new Promise((resolve) => setImmediate(resolve));
}


test('Test_HandleLinkClick_TestServerUnreachable_ExpectStayAndToast', async () => {
   const page = _installPage({ reachable: false });
   using cleanup = page.cleanup;

   const event = page.click(_createLink(ANIMALS_URL));
   await _settleNavigation();

   assert.equal(event.defaultPrevented, true);
   assert.deepEqual(page.fetched, [ANIMALS_URL]);
   assert.deepEqual(page.navigations, []);
   assert.equal(page.failures.length, 1);
});


test('Test_HandleLinkClick_TestServerReachable_ExpectNavigation', async () => {
   const page = _installPage({ reachable: true });
   using cleanup = page.cleanup;

   const event = page.click(_createLink(ANIMALS_URL));
   await _settleNavigation();

   assert.equal(event.defaultPrevented, true);
   assert.deepEqual(page.navigations, [ANIMALS_URL]);
   assert.deepEqual(page.failures, []);
});


test('Test_HandleLinkClick_TestClickInsideLink_ExpectNavigation', async () => {
   const page = _installPage({ reachable: true });
   using cleanup = page.cleanup;
   const link = _createLink(ANIMALS_URL);
   const label = createDomNode('span');
   link.appendChild(label);

   page.click(label);
   await _settleNavigation();

   assert.deepEqual(page.navigations, [ANIMALS_URL]);
});


test('Test_HandleLinkClick_TestModifiedClicks_ExpectBrowserDefault', async () => {
   const page = _installPage({ reachable: false });
   using cleanup = page.cleanup;
   const modifiedClicks = [
      { ctrlKey: true },
      { metaKey: true },
      { shiftKey: true },
      { altKey: true },
      { button: 1 },
   ];

   const events = modifiedClicks.map((overrides) => page.click(_createLink(ANIMALS_URL), overrides));
   await _settleNavigation();

   assert.deepEqual(events.map((event) => event.defaultPrevented), [false, false, false, false, false]);
   assert.deepEqual(page.fetched, []);
   assert.deepEqual(page.navigations, []);
});


test('Test_HandleLinkClick_TestExternalAndNewTabLinks_ExpectBrowserDefault', async () => {
   const page = _installPage({ reachable: false });
   using cleanup = page.cleanup;

   const external = page.click(_createLink('https://www.torontozoo.com/meettheguardians'));
   const newTab = page.click(_createLink(ANIMALS_URL, { target: '_blank' }));
   await _settleNavigation();

   assert.equal(external.defaultPrevented, false);
   assert.equal(newTab.defaultPrevented, false);
   assert.deepEqual(page.fetched, []);
});


test('Test_HandleLinkClick_TestSelfTargetLink_ExpectNavigation', async () => {
   const page = _installPage({ reachable: true });
   using cleanup = page.cleanup;

   page.click(_createLink(ANIMALS_URL, { target: PageNavigator.SELF_TARGET }));
   await _settleNavigation();

   assert.deepEqual(page.navigations, [ANIMALS_URL]);
});


test('Test_HandleLinkClick_TestNotALink_ExpectIgnored', async () => {
   const page = _installPage({ reachable: true });
   using cleanup = page.cleanup;

   const event = page.click(createDomNode('button'));
   await _settleNavigation();

   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(page.fetched, []);
});


test('Test_Open_TestServerUnreachable_ExpectStayAndToast', async () => {
   const page = _installPage({ reachable: false });
   using cleanup = page.cleanup;

   await PageNavigator.open(ANIMALS_URL);

   assert.deepEqual(page.navigations, []);
   assert.equal(page.failures.length, 1);
});


test('Test_Open_TestServerReachable_ExpectNavigation', async () => {
   const page = _installPage({ reachable: true });
   using cleanup = page.cleanup;

   await PageNavigator.open(ANIMALS_URL);

   assert.deepEqual(page.navigations, [ANIMALS_URL]);
   assert.deepEqual(page.failures, []);
});
