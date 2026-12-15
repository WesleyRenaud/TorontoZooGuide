import { ItineraryMapController } from './itineraryMapController.js';
import { ItineraryService } from './itineraryService.js';
import { MapFactory } from '../map/mapFactory.js';
import { MapStageController } from '../map/mapStageController.js';
import { VisitDateValidator } from '../visitDates/visitDateValidator.js';

export class ItineraryMapControllerBootstrap {
   static ITINERARY_MAP_FILTERS = Object.freeze({
      getIncludeOffDisplay: () => false,
      getIncludeClosedRestaurants: () => false,
      getIncludeClosedGiftShops: () => false,
      getIncludeClosedAttractions: () => false,
      getTransportationRoute: () => 'none',
      getSelectedTypes: () => [],
   });

   static getTodayISO() {
      const today = VisitDateValidator.getToday();

      return VisitDateValidator.isoDateString(
         today.getFullYear(),
         today.getMonth() + 1,
         today.getDate()
      );
   }

   static getItineraryMapElements() {
      return {
         mapInner: document.getElementById('mapInner'),
         tooltipEl: document.getElementById('tooltip'),
         hoverTooltipEl: document.getElementById('hoverTooltip'),
         showMapLabelsCheckbox: document.getElementById('showMapLabels'),
      };
   }

   static isCoordinateEditingEnabled() {
      const urlParams = new URLSearchParams(window.location.search);
      return urlParams.get('editCoords') === '1';
   }

   static createItineraryMapRuntime() {
      return MapFactory.createMapRuntime({
         ...ItineraryMapControllerBootstrap.getItineraryMapElements(),
         enableCoordinateEditing: ItineraryMapControllerBootstrap.isCoordinateEditingEnabled(),
         ...ItineraryMapControllerBootstrap.ITINERARY_MAP_FILTERS,
      });
   }

   static getItineraryMapDate(itinerary) {
      return String(itinerary?.date || ItineraryMapControllerBootstrap.getTodayISO());
   }

   static async refreshItineraryMap(runtime) {
      try {
         const itinerary = await ItineraryService.getItinerary();

         if (!itinerary || ItineraryService.isItineraryEmpty(itinerary)) {
            ItineraryMapController.clearItineraryMapDisplay(runtime);
            return;
         }

         await runtime.updater.updateMap(
            'custom',
            ItineraryMapControllerBootstrap.getItineraryMapDate(itinerary),
            { itinerary }
         );
      }
      catch (err) {
         console.error('Failed to load itinerary:', err);
         ItineraryMapController.clearItineraryMapDisplay(runtime);
      }
   }

   static bindItineraryMapEvents(runtime) {
      const { mapInner } = ItineraryMapControllerBootstrap.getItineraryMapElements();
      const { repositionTooltips } = runtime;
      const refreshMap = () => ItineraryMapControllerBootstrap.refreshItineraryMap(runtime);

      mapInner.querySelector(`#${MapStageController.STAGE_ID}`)
         .addEventListener('panzoomchange', repositionTooltips);
      window.addEventListener('resize', repositionTooltips);
      window.addEventListener('tzg:itineraryUpdated', refreshMap);

      return refreshMap;
   }
}
