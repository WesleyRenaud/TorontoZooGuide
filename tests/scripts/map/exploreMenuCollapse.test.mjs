import assert from 'node:assert/strict';
import test from 'node:test';

import { ExploreMenuCollapse } from '../../../scripts/map/exploreMenuCollapse.js';
import { Strings } from '../../../scripts/strings.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();

const COLLAPSED_PANEL_CLASS = 'side-panel left is-collapsed';


function _buildExploreMenu({ isCollapsed = true } = {}) {
   const panel = createDomNode('aside', isCollapsed ? COLLAPSED_PANEL_CLASS : 'side-panel left');
   const toggle = createDomNode('button', 'explore-menu-toggle');
   panel.appendChild(toggle);
   document.body.appendChild(panel);
   const nodesById = { [ExploreMenuCollapse.TOGGLE_ID]: toggle, [ExploreMenuCollapse.PANEL_ID]: panel };
   document.getElementById = (id) => nodesById[id] ?? null;
   return { panel, toggle };
}


function _buildMapPage({ isCollapsed = false, isMobile = true } = {}) {
   const { panel, toggle } = _buildExploreMenu({ isCollapsed });
   const mapContainer = createDomNode('div', 'map-container');
   const map = createDomNode('div');
   const calls = { scrolled: [], focused: [] };

   mapContainer.scrollIntoView = (options) => calls.scrolled.push(options);
   map.focus = (options) => calls.focused.push(options);
   document.body.appendChild(mapContainer);
   document.querySelector = (selector) => (selector === ExploreMenuCollapse.MAP_CONTAINER_SELECTOR ? mapContainer : null);
   const getElementById = document.getElementById;
   document.getElementById = (id) => (id === ExploreMenuCollapse.MAP_ID ? map : getElementById(id));
   window.matchMedia = () => ({ matches: isMobile });

   return { panel, toggle, calls };
}


test('Test_Bind_TestCollapsedMenu_ExpectShowLabelAndCollapsedState', () => {
   const { toggle } = _buildExploreMenu();

   ExploreMenuCollapse.bind();

   assert.equal(toggle.getAttribute('aria-expanded'), 'false');
   assert.equal(toggle.getAttribute('aria-label'), Strings.map.showExploreMenu);
});


test('Test_Bind_TestToggleClicks_ExpectMenuExpandsAndCollapses', () => {
   const { panel, toggle } = _buildExploreMenu();

   ExploreMenuCollapse.bind();
   toggle.click();

   assert.equal(panel.classList.contains('is-collapsed'), false);
   assert.equal(toggle.getAttribute('aria-expanded'), 'true');
   assert.equal(toggle.getAttribute('aria-label'), Strings.map.hideExploreMenu);

   toggle.click();

   assert.equal(panel.classList.contains('is-collapsed'), true);
   assert.equal(toggle.getAttribute('aria-expanded'), 'false');
   assert.equal(toggle.getAttribute('aria-label'), Strings.map.showExploreMenu);
});


test('Test_Bind_TestExpandedMenu_ExpectHideLabel', () => {
   const { toggle } = _buildExploreMenu({ isCollapsed: false });

   ExploreMenuCollapse.bind();

   assert.equal(toggle.getAttribute('aria-expanded'), 'true');
   assert.equal(toggle.getAttribute('aria-label'), Strings.map.hideExploreMenu);
});


test('Test_Bind_TestMissingToggle_ExpectNoError', () => {
   const panel = createDomNode('aside', COLLAPSED_PANEL_CLASS);
   document.getElementById = (id) => (id === ExploreMenuCollapse.PANEL_ID ? panel : null);

   ExploreMenuCollapse.bind();

   assert.equal(panel.classList.contains('is-collapsed'), true);
});


test('Test_Bind_TestMissingPanel_ExpectNoListener', () => {
   const toggle = createDomNode('button', 'explore-menu-toggle');
   document.getElementById = (id) => (id === ExploreMenuCollapse.TOGGLE_ID ? toggle : null);

   ExploreMenuCollapse.bind();
   toggle.click();

   assert.equal(toggle.getAttribute('aria-expanded'), null);
});


test('Test_CollapseAndShowMap_TestExpandedMobileMenu_ExpectCollapsedMapShownAndFocused', () => {
   const { panel, toggle, calls } = _buildMapPage();

   ExploreMenuCollapse.collapseAndShowMap();

   assert.equal(panel.classList.contains('is-collapsed'), true);
   assert.equal(toggle.getAttribute('aria-expanded'), 'false');
   assert.equal(toggle.getAttribute('aria-label'), Strings.map.showExploreMenu);
   assert.deepEqual(calls.scrolled, [{ block: 'start' }]);
   assert.deepEqual(calls.focused, [{ preventScroll: true }]);
});


test('Test_CollapseAndShowMap_TestDesktopLayout_ExpectMenuUnchanged', () => {
   const { panel, calls } = _buildMapPage({ isMobile: false });

   ExploreMenuCollapse.collapseAndShowMap();

   assert.equal(panel.classList.contains('is-collapsed'), false);
   assert.deepEqual(calls.scrolled, []);
   assert.deepEqual(calls.focused, []);
});


test('Test_CollapseAndShowMap_TestMissingExploreMenu_ExpectNoError', () => {
   document.getElementById = () => null;
   window.matchMedia = () => ({ matches: true });

   ExploreMenuCollapse.collapseAndShowMap();
});
