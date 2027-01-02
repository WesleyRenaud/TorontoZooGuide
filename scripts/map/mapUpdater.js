import { ValueNormalizer } from '../api/valueNormalizer.js';
import { ClosedExhibitFragment } from './closedExhibitFragment.js';
import { DateContext } from './dateContext.js';
import { FocusRequest } from './focusRequest.js';
import { ItineraryPathModel } from '../itinerary/itineraryPathModel.js';
import { ItineraryPathFragment } from './itineraryPathFragment.js';
import { LayerRequest } from './layerRequest.js';
import { ConnectionStatus } from '../shared/connectionStatus.js';
import { ItemType } from '../shared/enums/itemType.js';
import { SourceHelper } from './sourceHelper.js';
import { Strings } from '../strings.js';
import { TransportationRouteFragment } from './transportationRouteFragment.js';
import { TransportationRouteSourceFactory } from './transportationRouteSourceFactory.js';

export class MapUpdater {
   static buildUniqueTypes(types = []) {
      return Array.from(new Set(types));
   }

   static createMapUpdater({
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
   onDateContextChange = null,
}) {
      let lastPreset = null;
      let lastDateStr = null;
      let pendingOptions = null;
      let layerLoadFailed = false;
      let shownRequest = null;
      let deferredDeepLinkFocus = null;
      let shownClosedExhibits = [];

      function rememberLastMapRequest(preset, dateStr) {
         lastPreset = preset;
         lastDateStr = dateStr;
      }

      function focusIfRequested(options) {
         FocusRequest.scheduleFocusRequest(focus, options?.focus || null);
      }

      function clearRenderedMarkers() {
         markers.render([]);
         ItineraryPathFragment.clearItineraryPathOverlay();
         TransportationRouteFragment.hideTransportationRouteLayers();
      }

      function resolvePendingUpdateOptions(options) {
         let resolvedOptions = options;

         if (!resolvedOptions) {
            resolvedOptions = pendingOptions;
            pendingOptions = null;
         }

         if (resolvedOptions?.deepLinkFocus) {
            deferredDeepLinkFocus = resolvedOptions.focus;
         }

         if (deferredDeepLinkFocus && !resolvedOptions?.focus) {
            return {
               ...resolvedOptions,
               focus: deferredDeepLinkFocus,
            };
         }

         return resolvedOptions;
      }

      function getControlSnapshot() {
         return {
            includeOffDisplayAnimals: getIncludeOffDisplay(),
            includeClosedRestaurants: getIncludeClosedRestaurants(),
            includeClosedRestrooms: getIncludeClosedRestrooms(),
            includeClosedGiftShops: getIncludeClosedGiftShops(),
            includeClosedAttractions: getIncludeClosedAttractions(),
            transportationRoute: getTransportationRoute(),
            selectedTypes: getSelectedTypes(),
         };
      }

      function buildFocusContext(options) {
         const focusRow = options?.focus?.row || null;
         const focusType = ValueNormalizer.asTrimmedString(options?.focus?.type || focusRow?.type);

         return {
            focusRow,
            focusType,
         };
      }

      function buildRequestedLayers(dateCtx, options) {
         const controls = getControlSnapshot();
         const { focusRow, focusType } = buildFocusContext(options);

         const {
            ctx,
            selectedTypes,
         } = LayerRequest.buildLayerRequest({
            dateCtx,
            selectedTypes: controls.selectedTypes,
            transportationRoute: controls.transportationRoute,
            focusRow,
            focusType,
            includeOffDisplayAnimals: controls.includeOffDisplayAnimals,
            includeClosedRestaurants: controls.includeClosedRestaurants,
            includeClosedRestrooms: controls.includeClosedRestrooms,
            includeClosedGiftShops: controls.includeClosedGiftShops,
            includeClosedAttractions: controls.includeClosedAttractions,
         });

         return {
            ctx,
            selectedTypes,
         };
      }

      function syncItineraryTransportationRoute(itinerary) {
         const routeMarkers = LayerRequest.resolveItineraryTransportationRouteMarkers(itinerary);

         if (!routeMarkers) {
            TransportationRouteFragment.hideTransportationRouteLayers();
            return;
         }

         TransportationRouteFragment.showTransportationRouteMarkers(
            routeMarkers.route,
            routeMarkers.markerSequences
         );
      }

      async function renderItineraryOnly(itinerary, options) {
         try {
            syncItineraryTransportationRoute(itinerary);
            markers.render(LayerRequest.buildItineraryRows(itinerary));
            ItineraryPathFragment.renderItineraryPathOverlay(
               ItineraryPathModel.resolveItineraryPath(options, itinerary)
            );
            focusIfRequested(options);
            return true;
         } catch (err) {
            console.warn(Strings.itinerary.errors.failedToRenderLayers, err);
            clearRenderedMarkers();
            return true;
         }
      }

      function getStoredLayerRows(type) {
         return store.byType[type] || [];
      }

      async function fetchLayerRows(layer, ctx) {
         const source = sources[layer];

         if (!source) {
            return SourceHelper.setSourceRows(store, layer, getStoredLayerRows(layer));
         }

         try {
            return await source.fetch(ctx);
         } catch (error) {
            layerLoadFailed = true;
            return SourceHelper.setSourceRows(store, layer, getStoredLayerRows(layer));
         }
      }

      async function fetchSelectedLayers(selectedTypes, ctx) {
         const uniqueTypes = MapUpdater.buildUniqueTypes(selectedTypes);

         await Promise.all(
            uniqueTypes.map((layer) => fetchLayerRows(layer, ctx))
         );

         return uniqueTypes;
      }

      function combineLayerRows(selectedTypes = []) {
         return MapUpdater.buildUniqueTypes(selectedTypes)
            .flatMap((type) => getStoredLayerRows(type));
      }

      async function renderSelectedLayers(dateCtx, options = null) {
         const {
            ctx,
            selectedTypes,
         } = buildRequestedLayers(dateCtx, options);

         const closedExhibits = await ClosedExhibitFragment.fetchClosedExhibits(sources, ctx)
            .catch(() => {
               layerLoadFailed = true;
               return shownClosedExhibits;
            });
         ItineraryPathFragment.clearItineraryPathOverlay();

         if (ctx.transportationRoute === 'none') {
            TransportationRouteSourceFactory.clearTransportationRouteRows(store);
         }

         const fetchedTypes = selectedTypes.length === 0
            ? []
            : await fetchSelectedLayers(selectedTypes, ctx);

         if (!layerLoadFailed) {
            shownClosedExhibits = closedExhibits;
            ClosedExhibitFragment.setClosedExhibitOverlaysVisible(shownClosedExhibits);

            if (ctx.transportationRoute === 'none') {
               TransportationRouteFragment.hideTransportationRouteLayers();
            }
            else if (fetchedTypes.includes(ItemType.TRANSPORTATION_ROUTE)) {
               TransportationRouteFragment.showTransportationRouteLayer(store.transportationRouteLayer);
            }
         }

         if (layerLoadFailed) {
            return;
         }

         if (selectedTypes.length === 0) {
            clearRenderedMarkers();
            return;
         }

         markers.render(combineLayerRows(fetchedTypes));
         focusIfRequested(options);
      }

      async function run(dateCtx, options = null) {
         const itinerary = options?.itinerary || null;

         if (itinerary) {
            await renderItineraryOnly(itinerary, options);
            return;
         }

         await renderSelectedLayers(dateCtx, options);
      }

      async function updateMap(preset, dateStr, options = null) {
         layerLoadFailed = false;
         rememberLastMapRequest(preset, dateStr);

         const resolvedOptions = resolvePendingUpdateOptions(options);
         const dateContext = await DateContext.buildMapDateContext(preset, dateStr);
         onDateContextChange?.(dateContext);

         await run(dateContext, resolvedOptions);

         if (layerLoadFailed && shownRequest) {
            rememberLastMapRequest(shownRequest.preset, shownRequest.dateStr);
         }
         else if (layerLoadFailed) {
            ConnectionStatus.holdUntilSuccess();
         }
         else {
            shownRequest = { preset, dateStr, dateContext };
            deferredDeepLinkFocus = null;
            ConnectionStatus.releaseAfterSuccess();
         }

         return !layerLoadFailed;
      }

      function refetchWithCurrentControls(options) {
         if (!lastPreset) {
            pendingOptions = options;
            return null;
         }

         return updateMap(lastPreset, lastDateStr, options);
      }

      function focusFromSearchRow(payload) {
         const focusRequest = FocusRequest.normalizeSearchFocusRequest(payload);

         if (!focusRequest) {
            return;
         }

         if (focus.focus(focusRequest)) {
            return null;
         }

         return refetchWithCurrentControls({ focus: focusRequest });
      }

      function focusFromDeepLink(payload) {
         const resolved = FocusRequest.resolveDeepLinkFocus(payload);

         if (!resolved) {
            return;
         }

         if (resolved.mode === 'direct') {
            FocusRequest.scheduleFocusRequest(focus, resolved.focusRequest);
            return null;
         }

         return refetchWithCurrentControls({
            focus: resolved.focusRequest,
            deepLinkFocus: true,
         });
      }

      return {
         updateMap,
         refetchWithCurrentControls,
         focusFromSearchRow,
         focusFromDeepLink,
      };
   }
}
