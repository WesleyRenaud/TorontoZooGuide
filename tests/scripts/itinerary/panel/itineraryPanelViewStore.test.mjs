import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryPanelView } from '../../../../scripts/itinerary/panel/components/itineraryPanelView.js';
import { ItineraryPanelViewResolver } from '../../../../scripts/itinerary/panel/itineraryPanelViewResolver.js';
import { ItineraryPanelViewStore } from '../../../../scripts/itinerary/panel/itineraryPanelViewStore.js';
import { deferCleanup } from '../../helpers/deferCleanup.mjs';


test('Test_ResetActiveItineraryPanelView_TestList_ExpectList', () => {
   const originalSet = ItineraryPanelViewResolver.setItineraryPanelViewInUrl;
   ItineraryPanelViewResolver.setItineraryPanelViewInUrl = () => {};
   const view = ItineraryPanelView.ITINERARY_PANEL_VIEWS.list;

   using cleanup = deferCleanup(() => {
      ItineraryPanelViewResolver.setItineraryPanelViewInUrl = originalSet;
      ItineraryPanelViewStore.resetActiveItineraryPanelView(ItineraryPanelView.ITINERARY_PANEL_VIEWS.list);
   });

   ItineraryPanelViewStore.resetActiveItineraryPanelView(view);

   const activeView = ItineraryPanelViewStore.getActiveItineraryPanelView();

   assert.equal(activeView, view);
});


test('Test_SetActiveItineraryPanelView_TestDayPlanner_ExpectUrlUpdated', () => {
   const originalSet = ItineraryPanelViewResolver.setItineraryPanelViewInUrl;
   const urls = [];
   ItineraryPanelViewResolver.setItineraryPanelViewInUrl = (nextView) => { urls.push(nextView); };
   const view = ItineraryPanelView.ITINERARY_PANEL_VIEWS.dayPlanner;

   using cleanup = deferCleanup(() => {
      ItineraryPanelViewResolver.setItineraryPanelViewInUrl = originalSet;
      ItineraryPanelViewStore.resetActiveItineraryPanelView(ItineraryPanelView.ITINERARY_PANEL_VIEWS.list);
   });

   ItineraryPanelViewStore.resetActiveItineraryPanelView(ItineraryPanelView.ITINERARY_PANEL_VIEWS.list);
   ItineraryPanelViewStore.setActiveItineraryPanelView(view);

   const activeView = ItineraryPanelViewStore.getActiveItineraryPanelView();

   assert.equal(activeView, view);
   assert.deepEqual(urls, [view]);
});
