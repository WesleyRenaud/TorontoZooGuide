import { AppConfig } from '../config/appConfig.js';
import { FocusAnimator } from '../focus/focusAnimator.js';
import { MapDataSourceFactory } from './mapDataSourceFactory.js';
import { MapRuntimeFactory } from './mapRuntimeFactory.js';
import { MapStageController } from './mapStageController.js';
import { MapStore } from './mapStore.js';
import { MapUpdater } from './mapUpdater.js';
import { HoverFragment } from '../markers/hoverFragment.js';
import { MarkerController } from '../markers/markerController.js';
import { SpeciesFragment } from '../overlays/speciesFragment.js';
import { PanzoomAdapter } from './panzoomAdapter.js';

export class MapFactory {
   static createMapRuntime({
   mapInner,
   tooltipEl,
   hoverTooltipEl,
   showMapLabelsCheckbox = null,
   enableCoordinateEditing = false,
   getIncludeOffDisplay = () => false,
   getIncludeClosedRestaurants = () => false,
   getIncludeClosedRestrooms = () => false,
   getIncludeClosedGiftShops = () => false,
   getIncludeClosedAttractions = () => false,
   getTransportationRoute = () => 'none',
   getSelectedTypes = () => [],
   onDateContextChange = null,
} = {}) {
      const viewportEl = mapInner?.parentElement;

      if (!MapRuntimeFactory.hasRequiredRuntimeElements({ mapInner, tooltipEl, viewportEl })) {
         return null;
      }

      let panzoom = null;
      const stage = MapStageController.mount(mapInner, (rect) => {
         MapStageController.syncPan(panzoom, rect);
         resizeOpenPopup();
         MapStageController.syncAxisLock(panzoom, mapInner);
      });
      const fit = MapStageController.fit(mapInner);
      const panzoomOptions = {
         contain: AppConfig.DEFAULT_MAP_CONTAIN,
      };

      if (fit) {
         panzoomOptions.startX = fit.left;
         panzoomOptions.startY = fit.top;
      }

      panzoom = PanzoomAdapter.createPanzoom(stage, panzoomOptions);

      if (fit) {
         MapStageController.syncPan(panzoom, fit);
      }

      MapStageController.syncAxisLock(panzoom, mapInner);
      stage.addEventListener('panzoomzoom', () => {
         MapStageController.syncAxisLock(panzoom, mapInner);
      });
      stage.addEventListener('panzoomreset', () => {
         MapStageController.syncAxisLock(panzoom, mapInner);
      });
      const store = MapStore.createMapStore();
      const sources = MapDataSourceFactory.createDataSources(store);
      const hover = HoverFragment.createHoverTooltip(hoverTooltipEl);
      const speciesOverlay = SpeciesFragment.initSpeciesOverlay();

      const tooltip = MapRuntimeFactory.createMapTooltip({
         tooltipEl,
         mapInner,
         speciesOverlay,
         hover,
      });

      MapRuntimeFactory.initMapLabels(showMapLabelsCheckbox);

      const markers = MarkerController.createMarkerLayer({
         markerSurface: stage.querySelector(`#${MapStageController.MARKER_LAYER_ID}`),
         tooltip,
         hover,
         enableCoordinateEditing,
         panzoom,
         viewportEl: mapInner,
      });

      const focus = MapRuntimeFactory.createMapFocus({
         panzoom,
         mapInner,
         markers,
         tooltip,
         viewportEl,
      });

      const updater = MapUpdater.createMapUpdater({
         store,
         sources,
         markers,
         focus,
         getIncludeOffDisplay,
         getIncludeClosedRestaurants,
         getIncludeClosedRestrooms,
         getIncludeClosedGiftShops,
         getIncludeClosedAttractions,
         getTransportationRoute,
         getSelectedTypes,
         onDateContextChange,
      });

      const repositionTooltips = MapRuntimeFactory.createTooltipRepositioner({
         tooltip,
         hover,
      });

      stage?.addEventListener?.('panzoomchange', repositionTooltips);

      let previousWidth = window.innerWidth;

      function resizeOpenPopup() {
         const marker = tooltip.getOpenMarker();
         const widthChanged = window.innerWidth !== previousWidth;
         previousWidth = window.innerWidth;

         if (marker && widthChanged) {
            FocusAnimator.placeMarker({ panzoom, marker, viewportEl, tooltip, mapInner }, () => tooltip.repositionAndReveal());
         }

         repositionTooltips();
      }

      return {
         panzoom,
         store,
         sources,
         hover,
         tooltip,
         markers,
         focus,
         updater,
         repositionTooltips,
      };
   }
}
