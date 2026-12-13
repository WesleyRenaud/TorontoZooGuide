import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelView } from '../../../../scripts/itinerary/panel/components/itineraryPanelView.js';
import { ItineraryPanelViewResolver } from '../../../../scripts/itinerary/panel/itineraryPanelViewResolver.js';
import { ItineraryPanelViewStore } from '../../../../scripts/itinerary/panel/itineraryPanelViewStore.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';


test('Test_SetActiveItineraryPanelView_TestDayPlanner_ExpectUrlUpdated', () => {
   const originalSet = ItineraryPanelViewResolver.setItineraryPanelViewInUrl;
   const urls = [];
   ItineraryPanelViewResolver.setItineraryPanelViewInUrl = (nextView) => { urls.push(nextView); };
   const view = ItineraryPanelView.ITINERARY_PANEL_VIEWS.dayPlanner;

   using cleanup = deferCleanup(() => {
      ItineraryPanelViewResolver.setItineraryPanelViewInUrl = originalSet;
      ItineraryPanelViewStore.activePanelView = ItineraryPanelView.ITINERARY_PANEL_VIEWS.list;
   });

   ItineraryPanelViewStore.activePanelView = ItineraryPanelView.ITINERARY_PANEL_VIEWS.list;
   ItineraryPanelViewStore.setActiveItineraryPanelView(view);

   const activeView = ItineraryPanelViewStore.activePanelView;

   assert.equal(activeView, view);
   assert.deepEqual(urls, [view]);
});
