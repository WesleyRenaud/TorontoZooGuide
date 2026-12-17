import assert from 'node:assert/strict';
import { test } from 'node:test';

import { PanelNavigator } from '../../../../scripts/consoleOperations/shell/panelNavigator.js';

function _createClassList() {
   const classes = new Set();

   return {
      add: className => classes.add(className),
      remove: className => classes.delete(className),
      contains: className => classes.has(className),
      toggle: (className, enabled) => {
         if (enabled) {
            classes.add(className);
            return true;
         }

         classes.delete(className);
         return false;
      },
   };
}

function _createHeading() {
   return {
      attributes: {},
      focusCount: 0,
      setAttribute(name, value) {
         this.attributes[name] = value;
      },
      focus() {
         this.focusCount += 1;
      },
   };
}

function _createPanel(id, heading = null) {
   return {
      id,
      classList: _createClassList(),
      querySelector(selector) {
         if (selector === PanelNavigator.PANEL_HEADING_SELECTOR) {
            return heading;
         }

         return null;
      },
   };
}

function _createButton(panelId) {
   return {
      dataset: {
         panelTarget: panelId,
      },
      classList: _createClassList(),
      clickCount: 0,
      ariaCurrent: undefined,
      attributes: {},
      focusCount: 0,
      setAttribute(name, value) {
         this.attributes[name] = value;

         if (name === 'aria-current') {
            this.ariaCurrent = value;
         }
      },
      focus() {
         this.focusCount += 1;
      },
      removeAttribute(name) {
         if (name === 'aria-current') {
            this.ariaCurrent = undefined;
         }
      },
      click() {
         this.clickCount += 1;
      },
   };
}

function _createMenu() {
   return {
      listeners: {},
      addEventListener(name, listener) {
         this.listeners[name] = listener;
      },
   };
}

function _createDocumentMock({ panels, buttons, menu = null }) {
   return {
      querySelector(selector) {
         if (selector === PanelNavigator.MENU_SELECTOR) {
            return menu;
         }

         return null;
      },
      querySelectorAll(selector) {
         if (selector === '.console-operations-panel') {
            return panels;
         }

         if (selector === '.console-operations-menu-btn') {
            return buttons;
         }

         return [];
      },
   };
}

function _createKeydownEvent(key, target) {
   return {
      key,
      target,
      preventDefaultCount: 0,
      preventDefault() {
         this.preventDefaultCount += 1;
      },
   };
}

function _getTabIndexes(buttons) {
   return buttons.map(button => button.attributes.tabindex);
}

function _createUrlState(href = 'https://example.test/console-operations.html') {
   const location = { href };
   const history = {
      replaceState(_state, _title, url) {
         location.href = String(url);
      },
   };

   return {
      history,
      location,
   };
}


test('Test_CreateConsolePanelNavigator_TestActivate_ExpectUrlAndRestore', () => {
   const urlState = _createUrlState();
   const restaurantPanel = _createPanel('restaurantOpeningSchedulePanel');
   const giftShopPanel = _createPanel('giftShopOpeningSchedulePanel');
   const restaurantButton = _createButton('restaurantOpeningSchedulePanel');
   const giftShopButton = _createButton('giftShopOpeningSchedulePanel');
   const doc = _createDocumentMock({
      panels: [restaurantPanel, giftShopPanel],
      buttons: [restaurantButton, giftShopButton],
   });

   const navigator = PanelNavigator.createConsolePanelNavigator(doc, urlState);

   navigator.activatePanel(giftShopPanel);

   const url = new URL(urlState.location.href);

   assert.equal(
      url.searchParams.get(PanelNavigator.ACTIVE_CONSOLE_PANEL_QUERY_PARAM),
      'giftShopOpeningSchedulePanel'
   );

   assert.equal(giftShopPanel.classList.contains('active'), true);
   assert.equal(giftShopButton.classList.contains('active'), true);
   assert.equal(giftShopButton.ariaCurrent, 'page');
   assert.equal(restaurantButton.ariaCurrent, undefined);

   navigator.restorePanelFromUrl();

   assert.equal(giftShopButton.clickCount, 1);
   assert.equal(restaurantButton.clickCount, 0);
});


test('Test_CreateConsolePanelNavigator_TestHide_ExpectUrlCleared', () => {
   const urlState = _createUrlState();
   const panel = _createPanel('giftShopOpeningSchedulePanel');
   const button = _createButton('giftShopOpeningSchedulePanel');
   const doc = _createDocumentMock({
      panels: [panel],
      buttons: [button],
   });
   const navigator = PanelNavigator.createConsolePanelNavigator(doc, urlState);

   navigator.activatePanel(panel);
   navigator.hidePanels();

   assert.equal(
      new URL(urlState.location.href).searchParams.has(
         PanelNavigator.ACTIVE_CONSOLE_PANEL_QUERY_PARAM
      ),
      false
   );

   assert.equal(panel.classList.contains('active'), false);
   assert.equal(button.classList.contains('active'), false);
});


test('Test_ClearConsolePanelUrlParam_TestClear_ExpectRemoved', () => {
   const urlState = _createUrlState(
      'https://example.test/console-operations.html?panel=giftShopOpeningSchedulePanel'
   );

   PanelNavigator.clearConsolePanelUrlParam(urlState);

   assert.equal(
      new URL(urlState.location.href).searchParams.has(
         PanelNavigator.ACTIVE_CONSOLE_PANEL_QUERY_PARAM
      ),
      false
   );
});


test('Test_ActivatePanel_TestMenuButtonFocused_ExpectPanelHeadingFocused', () => {
   const heading = _createHeading();
   const panel = _createPanel('giftShopOpeningSchedulePanel', heading);
   const button = _createButton('giftShopOpeningSchedulePanel');
   const doc = _createDocumentMock({
      panels: [panel],
      buttons: [button],
   });
   doc.activeElement = button;
   const navigator = PanelNavigator.createConsolePanelNavigator(doc, _createUrlState());

   navigator.activatePanel(panel);

   assert.equal(panel.classList.contains('active'), true);
   assert.equal(heading.attributes.tabindex, '-1');
   assert.equal(heading.focusCount, 1);
});


test('Test_ActivatePanel_TestMenuButtonNotFocused_ExpectPanelHeadingNotFocused', () => {
   const heading = _createHeading();
   const panel = _createPanel('giftShopOpeningSchedulePanel', heading);
   const button = _createButton('giftShopOpeningSchedulePanel');
   const otherButton = _createButton('restaurantOpeningSchedulePanel');
   const doc = _createDocumentMock({
      panels: [panel],
      buttons: [button, otherButton],
   });
   const navigator = PanelNavigator.createConsolePanelNavigator(doc, _createUrlState());

   navigator.activatePanel(panel);

   doc.activeElement = otherButton;
   navigator.activatePanel(panel);

   navigator.activatePanel(null);

   assert.equal(panel.classList.contains('active'), false);
   assert.equal(heading.focusCount, 0);
   assert.equal(heading.attributes.tabindex, undefined);
});


test('Test_FocusConsolePanelHeading_TestMissingHeading_ExpectNoFocus', () => {
   const panelWithoutHeading = _createPanel('giftShopOpeningSchedulePanel');

   PanelNavigator.focusConsolePanelHeading(panelWithoutHeading);
   PanelNavigator.focusConsolePanelHeading(_createPanel('giftShopOpeningSchedulePanel'));
   PanelNavigator.focusConsolePanelHeading({ id: 'giftShopOpeningSchedulePanel' });
   PanelNavigator.focusConsolePanelHeading(null);

   assert.equal(PanelNavigator.isConsoleMenuButtonFocused(_createDocumentMock({
      panels: [],
      buttons: [],
   }), null), false);
});


test('Test_HandleConsoleMenuKeydown_TestArrowHomeEnd_ExpectFocusAndTabStopMoved', () => {
   const buttons = [
      _createButton('offDisplayPanel'),
      _createButton('onDisplayPanel'),
      _createButton('offDisplayForSeasonPanel'),
   ];
   const menu = _createMenu();
   const doc = _createDocumentMock({
      panels: [],
      buttons,
      menu,
   });

   PanelNavigator.createConsolePanelNavigator(doc, _createUrlState());

   const downEvent = _createKeydownEvent('ArrowDown', buttons[0]);
   menu.listeners.keydown(downEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['-1', '0', '-1']);
   assert.equal(buttons[1].focusCount, 1);
   assert.equal(downEvent.preventDefaultCount, 1);

   const wrapDownEvent = _createKeydownEvent('ArrowDown', buttons[2]);
   menu.listeners.keydown(wrapDownEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['0', '-1', '-1']);
   assert.equal(buttons[0].focusCount, 1);

   const wrapUpEvent = _createKeydownEvent('ArrowUp', buttons[0]);
   menu.listeners.keydown(wrapUpEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['-1', '-1', '0']);
   assert.equal(buttons[2].focusCount, 1);
   assert.equal(wrapUpEvent.preventDefaultCount, 1);

   const upEvent = _createKeydownEvent('ArrowUp', buttons[2]);
   menu.listeners.keydown(upEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['-1', '0', '-1']);

   const homeEvent = _createKeydownEvent('Home', buttons[1]);
   menu.listeners.keydown(homeEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['0', '-1', '-1']);
   assert.equal(buttons[0].focusCount, 2);
   assert.equal(homeEvent.preventDefaultCount, 1);

   const endEvent = _createKeydownEvent('End', buttons[0]);
   menu.listeners.keydown(endEvent);
   assert.deepEqual(_getTabIndexes(buttons), ['-1', '-1', '0']);
   assert.equal(buttons[2].focusCount, 2);
   assert.equal(endEvent.preventDefaultCount, 1);

   assert.deepEqual(buttons.map(button => button.clickCount), [0, 0, 0]);
});


test('Test_HandleConsoleMenuKeydown_TestUnhandledKeyOrTarget_ExpectNoChange', () => {
   const buttons = [
      _createButton('offDisplayPanel'),
      _createButton('onDisplayPanel'),
   ];
   const doc = _createDocumentMock({
      panels: [],
      buttons,
   });

   const enterEvent = _createKeydownEvent('Enter', buttons[0]);
   PanelNavigator.handleConsoleMenuKeydown(doc, enterEvent);

   const outsideEvent = _createKeydownEvent('ArrowDown', {});
   PanelNavigator.handleConsoleMenuKeydown(doc, outsideEvent);

   assert.deepEqual(_getTabIndexes(buttons), [undefined, undefined]);
   assert.deepEqual(buttons.map(button => button.focusCount), [0, 0]);
   assert.equal(enterEvent.preventDefaultCount, 0);
   assert.equal(outsideEvent.preventDefaultCount, 0);
});


test('Test_ActivatePanel_TestActiveMenuButton_ExpectActiveButtonTabStop', () => {
   const panel = _createPanel('onDisplayPanel');
   const buttons = [
      _createButton('offDisplayPanel'),
      _createButton('onDisplayPanel'),
   ];
   const doc = _createDocumentMock({
      panels: [panel],
      buttons,
   });
   const navigator = PanelNavigator.createConsolePanelNavigator(doc, _createUrlState());

   navigator.activatePanel(panel);

   assert.deepEqual(_getTabIndexes(buttons), ['-1', '0']);

   navigator.hidePanels();

   assert.deepEqual(_getTabIndexes(buttons), ['-1', '0']);
});
