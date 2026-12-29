import assert from 'node:assert/strict';
import { afterEach, beforeEach, test } from 'node:test';

import { TestPlaces } from '../../../helpers/testPlaces.mjs';
import { ItineraryPillView } from '../../../../../scripts/itinerary/panel/components/itineraryPillView.js';
import { DisclosureBinder } from '../../../../../scripts/shared/disclosureBinder.js';
import { ItemButtonName } from '../../../../../scripts/shared/itemButtonName.js';
import { Position } from '../../../../../scripts/shared/enums/position.js';
import { installDocument, teardownDocument } from '../../../helpers/domMock.mjs';
import { createDomNode } from '../../../helpers/domNodeMock.mjs';

const ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI = 'itinerary-day-open-pill itinerary-day-open-pill--with-menu';

let documentListeners = {};

beforeEach(() => {
   installDocument();
   documentListeners = {};
   document.addEventListener = (eventName, handler) => {
      documentListeners[eventName] = handler;
   };
   document.removeEventListener = (eventName, handler) => {
      if (documentListeners[eventName] === handler) {
         delete documentListeners[eventName];
      }
   };
});

afterEach(() => {
   teardownDocument();
});


function _escapeEvent(overrides = {}) {
   const event = {
      key: DisclosureBinder.ESCAPE_KEY,
      defaultPrevented: false,
      stopped: false,
      preventDefault() {
         event.defaultPrevented = true;
      },
      stopPropagation() {
         event.stopped = true;
      },
      ...overrides,
   };

   return event;
}


function _bindMenu() {
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const menuItems = [{ label: 'Remove', onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);
   const focusCalls = [];

   pill.appendChild(menu);
   menuButton.focus = () => {
      focusCalls.push(true);
      document.activeElement = menuButton;
   };
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      menuItems,
   });

   return { pill, menuButton, menuPanel, focusCalls };
}


test('Test_BuildPillMenuNodes_TestAccessible_ExpectHiddenPanel', () => {
   const menuAriaLabel = 'Scheduled item options';
   const unscheduleLabel = 'Unschedule';
   const menuItems = [
      { label: unscheduleLabel },
      { label: 'Remove' },
   ];

   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes(
      menuAriaLabel,
      menuItems
   );

   assert.ok(menu.classList.contains('itinerary-day-open-pill-menu'));
   assert.equal(menuButton.getAttribute('aria-label'), menuAriaLabel);
   assert.equal(menuButton.getAttribute('aria-haspopup'), 'menu');
   assert.equal(menuButton.getAttribute('aria-expanded'), 'false');
   assert.ok(menuButton.querySelector('.itinerary-day-open-pill-menu-dots'));
   assert.equal(menuPanel.getAttribute('role'), 'menu');
   assert.equal(menuPanel.hidden, true);
   assert.equal(
      menuPanel.querySelectorAll('.itinerary-day-open-pill-menu-item').length,
      menuItems.length
   );
   assert.equal(
      menuPanel.querySelectorAll('.itinerary-day-open-pill-menu-item')[Position.FIRST]?.textContent,
      unscheduleLabel
   );
});


test('Test_BuildPillMenuNodes_TestNamedItems_ExpectAriaWithItemName', () => {
   const label = 'Remove';
   const name = TestPlaces.animals.AFRICAN_LION;

   const { menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', [{ label, name }]);

   assert.equal(
      menuPanel.querySelectorAll('.itinerary-day-open-pill-menu-item')[Position.FIRST]?.getAttribute('aria-label'),
      ItemButtonName.fromLabel(label, name)
   );
});


test('Test_BindPillMenu_TestMenuButton_ExpectToggle', () => {
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const menuItems = [{ label: 'Remove', onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);

   pill.appendChild(menu);
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      menuItems,
   });
   menuButton.click();

   assert.equal(menuPanel.hidden, false);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'true');
   assert.ok(pill.classList.contains('itinerary-day-open-pill--menu-open'));

   menuButton.click();

   assert.equal(menuPanel.hidden, true);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'false');
   assert.equal(pill.classList.contains('itinerary-day-open-pill--menu-open'), false);
});


test('Test_BindPillMenu_TestOutsideClick_ExpectClosed', () => {
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const outside = createDomNode('div');
   const menuItems = [{ label: 'Remove', onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);

   pill.appendChild(menu);
   document.body.appendChild(outside);
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      menuItems,
   });
   menuButton.click();
   documentListeners.click?.({ target: outside });

   assert.equal(menuPanel.hidden, true);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'false');
});


test('Test_BindPillMenu_TestPanelClick_ExpectStopPropagation', () => {
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const menuItems = [{ label: 'Remove', onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);
   const stopped = [];

   pill.appendChild(menu);
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      menuItems,
   });
   menuButton.click();
   menuPanel.listeners.click({
      stopPropagation() {
         stopped.push(true);
      },
   });

   assert.equal(menuPanel.hidden, false);
   assert.deepEqual(stopped, [true]);
});


test('Test_BindPillMenu_TestCleanup_ExpectUnbind', () => {
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const menuItems = [{ label: 'Remove', onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);

   pill.appendChild(menu);
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      menuItems,
   });
   menuButton.click();
   pill.__tzgCleanup?.();

   assert.equal(menuPanel.hidden, true);
   assert.equal(documentListeners.click, undefined);
   assert.equal(documentListeners.keydown, undefined);
});


test('Test_BindPillMenu_TestMenuItemAction_ExpectInvokeAndClose', async () => {
   let removed = false;
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   const menuItems = [{ label: 'Remove', onAction: async () => { removed = true; } }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);

   pill.appendChild(menu);
   ItineraryPillView.bindPillMenu(pill, { menuButton, menuPanel, menuItems });
   menuButton.click();
   menuPanel.querySelector('.itinerary-day-open-pill-menu-item')?.click();

   assert.equal(removed, true);
   assert.equal(menuPanel.hidden, true);
});


test('Test_BindPillMenu_TestGetMenuItems_ExpectRefreshOnReopen', () => {
   const firstLabel = 'Unschedule';
   const secondLabel = 'Remove';
   const pill = createDomNode('span', ITINERARY_DAY_OPEN_PILL_ITINERARY_DAY_OPEN_PILL_WI);
   let menuItems = [{ label: firstLabel, onAction: () => {} }];
   const { menu, menuButton, menuPanel } = ItineraryPillView.buildPillMenuNodes('Menu', menuItems);

   pill.appendChild(menu);
   ItineraryPillView.bindPillMenu(pill, {
      menuButton,
      menuPanel,
      getMenuItems: () => menuItems,
   });
   menuButton.click();
   const firstText = menuPanel.querySelector('.itinerary-day-open-pill-menu-item')?.textContent;
   menuButton.click();
   menuItems = [{ label: secondLabel, onAction: () => {} }];
   menuButton.click();

   assert.equal(firstText, firstLabel);
   assert.equal(
      menuPanel.querySelector('.itinerary-day-open-pill-menu-item')?.textContent,
      secondLabel
   );
});


test('Test_BindPillMenu_TestEscapeWhenOpen_ExpectClosedAndFocusRestored', () => {
   const { pill, menuButton, menuPanel, focusCalls } = _bindMenu();

   document.activeElement = menuButton;
   menuButton.click();
   documentListeners.keydown(_escapeEvent());

   assert.equal(menuPanel.hidden, true);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'false');
   assert.equal(pill.classList.contains('itinerary-day-open-pill--menu-open'), false);
   assert.deepEqual(focusCalls, [true]);
});


test('Test_BindPillMenu_TestEscapeWhenClosed_ExpectUnchanged', () => {
   const { menuButton, menuPanel, focusCalls } = _bindMenu();
   const event = _escapeEvent();

   document.activeElement = menuButton;
   documentListeners.keydown(event);

   assert.equal(menuPanel.hidden, true);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'false');
   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(focusCalls, []);
});


test('Test_BindPillMenu_TestEscapeWhenFocusElsewhere_ExpectStaysOpen', () => {
   const { menuButton, menuPanel, focusCalls } = _bindMenu();
   const outside = createDomNode('button');
   const event = _escapeEvent();

   menuButton.click();
   document.activeElement = outside;
   documentListeners.keydown(event);

   assert.equal(menuPanel.hidden, false);
   assert.equal(menuButton.getAttribute('aria-expanded'), 'true');
   assert.equal(event.defaultPrevented, false);
   assert.deepEqual(focusCalls, []);
});
