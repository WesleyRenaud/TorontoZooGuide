import { ItineraryMapControllerBootstrap } from './itineraryMapControllerBootstrap.js';
import { ItineraryPathFragment } from '../map/itineraryPathFragment.js';
import { MapViewControls } from '../map/mapViewControls.js';
import { TransportationRouteFragment } from '../map/transportationRouteFragment.js';
import { MapBootstrap } from '../pages/mapBootstrap.js';

export class ItineraryMapController {
   static itineraryMapRuntime = null;

   static clearItineraryMapDisplay(runtime) {
      runtime?.markers?.render([]);
      ItineraryPathFragment.clearItineraryPathOverlay();
      TransportationRouteFragment.hideTransportationRouteLayers();
   }

   static initItineraryMap() {
      if (ItineraryMapController.itineraryMapRuntime) {
         return ItineraryMapController.itineraryMapRuntime;
      }

      const runtime = ItineraryMapControllerBootstrap.createItineraryMapRuntime();

      if (!runtime) return;

      ItineraryMapController.itineraryMapRuntime = runtime;

      MapBootstrap.paintPinKey();

      MapViewControls.bind(
         document.getElementById('mapViewControls'),
         document.getElementById('mapInner'),
         runtime.panzoom
      );

      const refreshMap = ItineraryMapControllerBootstrap.bindItineraryMapEvents(runtime);
      void refreshMap();

      return runtime;
   }
}
