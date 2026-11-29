import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryRenderer } from '../../../scripts/itinerary/itineraryRenderer.js';
import { RenderView } from '../../../scripts/itinerary/panel/renderView.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { installDomTestHooks } from '../helpers/domTestSetup.mjs';

installDomTestHooks();


test('Test_GetItineraryPanelBody_TestMissingPanel_ExpectNull', () => {
   const body = ItineraryRenderer.getItineraryPanelBody();

   assert.equal(body, null);
});


test('Test_GetItineraryPanelBody_TestPresentPanel_ExpectBody', () => {
   const body = document.createElement('div');
   const originalQuery = document.querySelector;
   document.querySelector = (selector) => {
      if (selector === '.itinerary-panel .side-panel-body') {
         return body;
      }
      return originalQuery.call(document, selector);
   };

   using cleanup = deferCleanup(() => {
      document.querySelector = originalQuery;
   });

   const panelBody = ItineraryRenderer.getItineraryPanelBody();

   assert.equal(panelBody, body);
});


test('Test_RenderItineraryPanel_TestBodyEl_ExpectDelegatesToRenderView', () => {
   const originalRender = RenderView.renderItineraryPanelInto;
   const calls = [];
   const rendered = 'rendered';
   RenderView.renderItineraryPanelInto = (bodyEl) => {
      calls.push(bodyEl);
      return rendered;
   };
   const bodyEl = document.createElement('div');

   using cleanup = deferCleanup(() => {
      RenderView.renderItineraryPanelInto = originalRender;
   });

   const result = ItineraryRenderer.renderItineraryPanel(bodyEl);

   assert.equal(result, rendered);
   assert.deepEqual(calls, [bodyEl]);
});
