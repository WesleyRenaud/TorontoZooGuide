import { VisitDateResolver } from '../itinerary/visitDateResolver.js';
import { LikelihoodColors } from '../likelihood/likelihoodColors.js';
import { ExploreMenuCollapse } from '../map/exploreMenuCollapse.js';
import { LoadInlineZooMapLoader } from '../map/loadInlineZooMapLoader.js';
import { MapFactory } from '../map/mapFactory.js';
import { MapViewControls } from '../map/mapViewControls.js';
import { TransportationRouteControlsController } from '../map/transportationRouteControlsController.js';
import { MapPageBootstrap } from './mapPageBootstrap.js';
import { OfflineRecovery } from '../offline/offlineRecovery.js';
import { ServiceWorkerRegistration } from '../offline/serviceWorkerRegistration.js';
import { PageNavigator } from '../shared/pageNavigator.js';
import { PointerFocusMarker } from '../shared/pointerFocusMarker.js';
import { ExploreFragment } from '../updates/exploreFragment.js';

export class MapBootstrap {
   static paintPinKey() {
      const bar = document.querySelector('.map-pin-key-bar');

      if (!bar) return;

      bar.style.backgroundImage = LikelihoodColors.toGradient();
   }

   static bindPinKeyVisibility() {
      const pinKey = document.querySelector('.map-pin-key');
      const animalsCheckbox = document.querySelector('input[value="animal"]');

      if (!pinKey || !animalsCheckbox) {
         return () => {};
      }

      const syncPinKeyVisibility = () => {
         pinKey.hidden = !animalsCheckbox.checked;
      };

      syncPinKeyVisibility();

      return syncPinKeyVisibility;
   }

   static async initMapRuntime(elements, syncPinKeyVisibility) {
      const svgReady = LoadInlineZooMapLoader.loadInlineZooMap();
      const transportationReady = TransportationRouteControlsController.initTransportationRouteControls(
         elements.transportationRoutesEl,
      );
      const earliestVisitNoonReady = VisitDateResolver.resolveEarliestSelectableVisitDateNoon();

      const [svgResult, transportationResult] = await Promise.allSettled([
         svgReady,
         transportationReady,
      ]);

      if (svgResult.status === 'rejected') {
         throw svgResult.reason;
      }

      if (transportationResult.status === 'rejected') {
         OfflineRecovery.retryWhenOnline(
            () => TransportationRouteControlsController.initTransportationRouteControls(
               elements.transportationRoutesEl,
            ),
         );
      }

      const earliestVisitNoon = await earliestVisitNoonReady;

      let explore = null;
      let search = null;
      const updates = ExploreFragment.createExploreUpdates({
         listEl: elements.exploreUpdatesListEl,
      });

      const runtime = MapFactory.createMapRuntime(MapPageBootstrap.createRuntimeOptions(elements, {
         getSelectedTypes: () => explore?.getSelectedTypes?.() || [],
         updates,
      }));

      if (!runtime) return;

      MapViewControls.bind(document.getElementById('mapViewControls'), elements.mapInner, runtime.panzoom);

      const { updater } = runtime;
      const getSearch = () => search;

      let updateFilter = null;
      explore = MapPageBootstrap.initMapExploreFilter({
         onChange: () => updateFilter(),
      });

      search = MapPageBootstrap.initMapSearch({
         elements,
         explore,
         updater,
      });

      updateFilter = MapPageBootstrap.initMapPageControls({
         elements,
         updater,
         getSearch,
         explore,
         syncPinKeyVisibility,
         earliestSelectableNoon: earliestVisitNoon,
      });

      MapPageBootstrap.initMapDeepLinkFocus(updater);

      MapPageBootstrap.triggerInitialMapUpdate(elements.mapPreset);
   }

   static async initMapPage() {
      PointerFocusMarker.bindTextInputs();
      PageNavigator.bind();
      ServiceWorkerRegistration.register();
      MapBootstrap.paintPinKey();
      const syncPinKeyVisibility = MapBootstrap.bindPinKeyVisibility();

      ExploreMenuCollapse.bind();

      const elements = MapPageBootstrap.getMapPageElements();

      if (!MapPageBootstrap.hasRequiredMapPageElements(elements)) return;

      await OfflineRecovery.runWithRetry(() => MapBootstrap.initMapRuntime(elements, syncPinKeyVisibility));
   }
}
