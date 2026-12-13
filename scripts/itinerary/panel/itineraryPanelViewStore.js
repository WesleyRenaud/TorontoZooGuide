import { ItineraryPanelView } from './components/itineraryPanelView.js';
import { ItineraryPanelViewResolver } from './itineraryPanelViewResolver.js';

export class ItineraryPanelViewStore {
   static activePanelView = ItineraryPanelViewResolver.getItineraryPanelViewFromUrl();

   static setActiveItineraryPanelView(view) {
      ItineraryPanelViewStore.activePanelView = view;
      ItineraryPanelViewResolver.setItineraryPanelViewInUrl(view);
   }

   static makeItineraryPanelViewShell() {
      return ItineraryPanelView.makeItineraryPanelViews({
         activeView: ItineraryPanelViewStore.activePanelView,
         onViewChange: ItineraryPanelViewStore.setActiveItineraryPanelView,
      });
   }
}
