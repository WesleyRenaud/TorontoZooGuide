import assert from 'node:assert/strict';
import test from 'node:test';

import { OverlayBackgroundInert } from '../../../scripts/overlays/overlayBackgroundInert.js';
import { createDomNode } from '../helpers/domNodeMock.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


function _buildPage() {
   const page = createDomNode('div', 'page');
   const sidebar = createDomNode('aside', 'sidebar');
   const main = createDomNode('main', 'main');
   const map = createDomNode('div', 'map');
   const mountEl = createDomNode('div', 'itinerary-flow');
   const script = createDomNode('script');
   const calendar = createDomNode('div', 'flatpickr-calendar');
   const alreadyInert = createDomNode('div', 'already-inert');
   const overlay = createDomNode('div', 'tzg-popup');

   alreadyInert.setAttribute('inert', '');
   main.append(map, mountEl);
   mountEl.append(script, calendar, alreadyInert, overlay);
   page.append(sidebar, main);
   document.body.appendChild(page);

   return { page, sidebar, main, map, mountEl, script, calendar, alreadyInert, overlay };
}


test('Test_MarkBackgroundInert_TestNestedOverlay_ExpectSiblingsUpToBodyInert', () => {
   const nodes = _buildPage();
   const backgroundInert = new OverlayBackgroundInert();

   backgroundInert.markBackgroundInert(nodes.overlay);

   assert.equal(nodes.alreadyInert.hasAttribute('inert'), true);
   assert.equal(nodes.map.hasAttribute('inert'), true);
   assert.equal(nodes.sidebar.hasAttribute('inert'), true);
   assert.equal(nodes.overlay.hasAttribute('inert'), false);
   assert.equal(nodes.mountEl.hasAttribute('inert'), false);
   assert.equal(nodes.main.hasAttribute('inert'), false);
});


test('Test_MarkBackgroundInert_TestNonContentAndCalendarSiblings_ExpectLeftInteractive', () => {
   const nodes = _buildPage();
   const backgroundInert = new OverlayBackgroundInert();

   backgroundInert.markBackgroundInert(nodes.overlay);

   assert.equal(nodes.script.hasAttribute('inert'), false);
   assert.equal(nodes.calendar.hasAttribute('inert'), false);
});


test('Test_RestoreBackground_TestMarkedSiblings_ExpectOnlyOwnMarksRemoved', () => {
   const nodes = _buildPage();
   const backgroundInert = new OverlayBackgroundInert();

   backgroundInert.markBackgroundInert(nodes.overlay);
   backgroundInert.restoreBackground();

   assert.equal(nodes.map.hasAttribute('inert'), false);
   assert.equal(nodes.sidebar.hasAttribute('inert'), false);
   assert.equal(nodes.alreadyInert.hasAttribute('inert'), true);
});


test('Test_MarkBackgroundInert_TestMissingOverlay_ExpectNothingMarked', () => {
   const nodes = _buildPage();
   const backgroundInert = new OverlayBackgroundInert();

   backgroundInert.markBackgroundInert(null);
   backgroundInert.restoreBackground();

   assert.equal(nodes.sidebar.hasAttribute('inert'), false);
});


test('Test_MarkBackgroundInert_TestNoDocument_ExpectNoThrow', () => {
   const overlay = createDomNode('div', 'tzg-popup');
   const backgroundInert = new OverlayBackgroundInert();
   const savedDocument = globalThis.document;

   delete globalThis.document;
   backgroundInert.markBackgroundInert(overlay);
   globalThis.document = savedDocument;

   assert.equal(overlay.hasAttribute('inert'), false);
});


test('Test_IsRelatedPopup_TestCalendarDescendant_ExpectTrue', () => {
   const calendar = createDomNode('div', 'flatpickr-calendar');
   const input = createDomNode('input');
   calendar.appendChild(input);

   assert.equal(OverlayBackgroundInert.isRelatedPopup(input), true);
   assert.equal(OverlayBackgroundInert.isRelatedPopup(createDomNode('button')), false);
   assert.equal(OverlayBackgroundInert.isRelatedPopup(null), false);
   assert.equal(OverlayBackgroundInert.isRelatedPopup({}), false);
});


test('Test_ShouldSkipBackgroundElement_TestMissingSibling_ExpectTrue', () => {
   const overlay = createDomNode('div', 'tzg-popup');

   assert.equal(OverlayBackgroundInert.shouldSkipBackgroundElement(null, overlay), true);
   assert.equal(OverlayBackgroundInert.shouldSkipBackgroundElement(overlay, overlay), true);
   assert.equal(OverlayBackgroundInert.shouldSkipBackgroundElement(createDomNode('div'), overlay), false);
});
