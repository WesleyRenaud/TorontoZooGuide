import assert from 'node:assert/strict';
import test from 'node:test';

import { TestPlaces } from '../helpers/testPlaces.mjs';
import { ConnectionStatus } from '../../../scripts/shared/connectionStatus.js';
import { ClosedExhibitFragment } from '../../../scripts/map/closedExhibitFragment.js';
import { ClosedExhibitOverlayHelper } from '../../../scripts/map/closedExhibitOverlayHelper.js';
import { DateContext } from '../../../scripts/map/dateContext.js';
import { FocusRequest } from '../../../scripts/map/focusRequest.js';
import { ItineraryPathFragment } from '../../../scripts/map/itineraryPathFragment.js';
import { ItineraryPathModel } from '../../../scripts/itinerary/itineraryPathModel.js';
import { LayerRequest } from '../../../scripts/map/layerRequest.js';
import { MapUpdater } from '../../../scripts/map/mapUpdater.js';
import { Strings } from '../../../scripts/strings.js';
import { SourceHelper } from '../../../scripts/map/sourceHelper.js';
import { ItemType } from '../../../scripts/shared/enums/itemType.js';
import { Position } from '../../../scripts/shared/enums/position.js';
import { TransportationRouteFragment } from '../../../scripts/map/transportationRouteFragment.js';
import { TransportationRouteProvider } from '../../../scripts/map/transportationRouteProvider.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';
import { VisitDateValidator } from '../../../scripts/visitDates/visitDateValidator.js';

const FETCHED_LION = 'Fetched Lion';
const STORED_LION = 'Stored Lion';
const STORED_PEAKS = 'Stored Peaks';
const FAILED_TO_FETCH = 'Failed to fetch';
const CLOSED_AFRICAN_RAINFOREST = 'african-rainforest';
const CLOSED_MALAYAN_WOODS = 'malayan-woods';

function _createUpdaterDeps(overrides = {}) {
   const rendered = [];
   const focusScheduled = [];
   const store = {
      byType: {
         animal: [{ species: STORED_LION, type: 'animal' }],
         restaurant: [{ name: STORED_PEAKS, type: 'restaurant' }],
      },
   };

   return {
      store,
      sources: {
         animal: {
            fetch: async () => SourceHelper.setSourceRows(store, 'animal', [
               { species: FETCHED_LION, type: 'animal' },
            ]),
         },
         restaurant: {
            fetch: async () => SourceHelper.setSourceRows(store, 'restaurant', [
               { name: STORED_PEAKS, type: 'restaurant' },
            ]),
         },
      },
      markers: {
         render: (rows) => { rendered.push(rows); },
      },
      focus: { id: 'focus' },
      getIncludeOffDisplay: () => false,
      getIncludeClosedRestaurants: () => false,
      getIncludeClosedRestrooms: () => false,
      getIncludeClosedGiftShops: () => false,
      getIncludeClosedAttractions: () => false,
      getTransportationRoute: () => 'none',
      getSelectedTypes: () => ['animal', 'restaurant'],
      onDateContextChange: null,
      rendered,
      focusScheduled,
      ...overrides,
   };
}


function _setupClosedExhibitUpdater() {
   const state = {
      closedExhibits: [CLOSED_AFRICAN_RAINFOREST],
      closedExhibitsFail: false,
      layersFail: false,
   };
   const overlays = [CLOSED_AFRICAN_RAINFOREST, CLOSED_MALAYAN_WOODS].map((key) => ({
      id: ClosedExhibitOverlayHelper.getClosedExhibitOverlayId(key),
      key,
      style: { display: 'none' },
   }));
   const originalDocument = globalThis.document;
   const originalBuildDate = DateContext.buildMapDateContext;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;

   globalThis.document = {
      querySelectorAll: (selector) => (
         selector === ClosedExhibitOverlayHelper.CLOSED_EXHIBIT_OVERLAY_SELECTOR ? overlays : []
      ),
      getElementById: (id) => overlays.find((overlay) => overlay.id === id),
   };
   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: options.dateCtx,
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};

   const cleanup = () => {
      globalThis.document = originalDocument;
      DateContext.buildMapDateContext = originalBuildDate;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
   };

   const visible = () => overlays
      .filter((overlay) => overlay.style.display !== 'none')
      .map((overlay) => overlay.key);

   const duringLayerFetch = [];
   const updater = MapUpdater.createMapUpdater(_createUpdaterDeps({
      sources: {
         closedExhibit: {
            fetch: async () => {
               if (state.closedExhibitsFail) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return state.closedExhibits;
            },
         },
         [ItemType.ANIMAL]: {
            fetch: async () => {
               duringLayerFetch.push(visible());

               if (state.layersFail) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return [];
            },
         },
      },
      getTransportationRoute: () => Strings.map.presetIds.summer,
      getSelectedTypes: () => [ItemType.ANIMAL],
   }));

   return {
      state,
      updater,
      visible,
      duringLayerFetch,
      cleanup,
   };
}


function _setupRouteUpdater() {
   const state = {
      route: 'winter',
      offline: false,
      layersFail: false,
   };
   let visibleRoute = null;
   const store = {
      byType: {
         [ItemType.ANIMAL]: [],
         [ItemType.TRANSPORTATION_STATION]: [],
         [ItemType.TRANSPORTATION_ROUTE]: [],
      },
   };
   const originalBuildDate = DateContext.buildMapDateContext;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;
   const originalShowRoute = TransportationRouteFragment.showTransportationRouteLayer;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: {
         ...options.dateCtx,
         transportationRoute: options.transportationRoute,
      },
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};
   TransportationRouteFragment.hideTransportationRouteLayers = () => {
      visibleRoute = null;
   };
   TransportationRouteFragment.showTransportationRouteLayer = (route) => {
      visibleRoute = route;
   };

   const routeSource = TransportationRouteProvider.createTransportationRouteSource(store, {
      fetchTransportationRoute: async () => {
         if (state.offline) {
            throw new TypeError(FAILED_TO_FETCH);
         }

         return {
            route: state.route,
            transportationStations: [],
         };
      },
   });

   const updater = MapUpdater.createMapUpdater(_createUpdaterDeps({
      store,
      sources: {
         [ItemType.TRANSPORTATION_ROUTE]: routeSource,
         [ItemType.ANIMAL]: {
            fetch: async () => {
               if (state.offline || state.layersFail) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return [];
            },
         },
      },
      getTransportationRoute: () => 'current',
      getSelectedTypes: () => [ItemType.ANIMAL, ItemType.TRANSPORTATION_ROUTE],
   }));

   return {
      state,
      updater,
      visibleRoute: () => visibleRoute,
      cleanup: () => {
         DateContext.buildMapDateContext = originalBuildDate;
         LayerRequest.buildLayerRequest = originalBuildLayer;
         ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
         TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
         TransportationRouteFragment.showTransportationRouteLayer = originalShowRoute;
         ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
         ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      },
   };
}


test('Test_BuildUniqueTypes_TestDuplicates_ExpectUnique', () => {
   const animal = ItemType.ANIMAL;
   const restaurant = ItemType.RESTAURANT;

   const types = MapUpdater.buildUniqueTypes([animal, animal, restaurant]);

   assert.deepEqual(types, [animal, restaurant]);
});


test('Test_BuildUniqueTypes_TestMissing_ExpectEmpty', () => {
   const types = MapUpdater.buildUniqueTypes();

   assert.deepEqual(types, []);
});


test('Test_CreateMapUpdater_TestUpdateMapLayers_ExpectRenderAndFocus', async () => {
   const deps = _createUpdaterDeps();
   const dateContexts = [];
   const closedSyncs = [];
   const layerBuilds = [];
   const focusCalls = [];
   const pathClears = [];
   const routeHides = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalSchedule = FocusRequest.scheduleFocusRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({
      preset,
      dateStr,
      month: 'JUN',
      day: 15,
      year: 2026,
   });
   ClosedExhibitFragment.fetchClosedExhibits = async (...args) => {
      closedSyncs.push(args);
      return [];
   };
   LayerRequest.buildLayerRequest = (options) => {
      layerBuilds.push(options);
      return {
         ctx: {
            ...options.dateCtx,
            selected: options.selectedTypes,
            transportationRoute: options.transportationRoute,
         },
         selectedTypes: options.selectedTypes,
      };
   };
   FocusRequest.scheduleFocusRequest = (focus, request) => {
      focusCalls.push([focus, request]);
   };
   ItineraryPathFragment.clearItineraryPathOverlay = () => { pathClears.push(true); };
   TransportationRouteFragment.hideTransportationRouteLayers = () => { routeHides.push(true); };

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      FocusRequest.scheduleFocusRequest = originalSchedule;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
   });

   const updater = MapUpdater.createMapUpdater({
      ...deps,
      onDateContextChange: (ctx) => dateContexts.push(ctx),
   });

   const focus = { type: ItemType.ANIMAL, row: { species: TestPlaces.animals.AFRICAN_LION } };
   await updater.updateMap('today', null, { focus });

   assert.equal(dateContexts.length, Position.SECOND);
   assert.equal(closedSyncs.length, 1);
   assert.ok(pathClears.length >= 1);
   assert.ok(routeHides.length >= 1);
   assert.deepEqual(deps.rendered.at(Position.LAST), [
      { species: FETCHED_LION, type: 'animal' },
      { name: STORED_PEAKS, type: 'restaurant' },
   ]);
   assert.deepEqual(focusCalls.at(Position.LAST)[Position.SECOND], focus);

   await updater.refetchWithCurrentControls(null);
   assert.equal(deps.rendered.length, 2);
});


test('Test_CreateMapUpdater_TestTransportationRouteNone_ExpectRouteLayersHidden', async () => {
   const deps = _createUpdaterDeps({
      getTransportationRoute: () => 'none',
      getSelectedTypes: () => [ItemType.ANIMAL],
      store: {
         byType: {
            [ItemType.ANIMAL]: [{ species: STORED_LION, type: ItemType.ANIMAL }],
            [ItemType.TRANSPORTATION_STATION]: [
               { name: TestPlaces.transportation.MAIN_ZOOMOBILE_STATION, type: ItemType.TRANSPORTATION_STATION },
            ],
            [ItemType.TRANSPORTATION_ROUTE]: [
               { name: 'summer', type: ItemType.TRANSPORTATION_ROUTE },
            ],
         },
      },
   });
   const routeHides = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;

   DateContext.buildMapDateContext = async () => ({ month: 'JUL', day: 15, year: 2026 });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: {
         month: 'JUL',
         day: 15,
         transportationRoute: options.transportationRoute,
      },
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   TransportationRouteFragment.hideTransportationRouteLayers = () => { routeHides.push(true); };

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   await updater.updateMap(Strings.map.presetIds.summer, null);

   assert.ok(routeHides.length >= 1);
   assert.deepEqual(deps.store.byType[ItemType.TRANSPORTATION_STATION], []);
   assert.deepEqual(deps.store.byType[ItemType.TRANSPORTATION_ROUTE], []);
   assert.deepEqual(deps.rendered.at(Position.LAST), [
      { species: STORED_LION, type: ItemType.ANIMAL },
   ]);
});


test('Test_CreateMapUpdater_TestEmptySelectedTypes_ExpectCleared', async () => {
   const deps = _createUpdaterDeps({
      getSelectedTypes: () => [],
   });
   const routeHides = [];
   const pathClears = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;

   DateContext.buildMapDateContext = async () => ({ month: 'JUN', day: 1, year: 2026 });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = () => ({
      ctx: {},
      selectedTypes: [],
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => { pathClears.push(true); };
   TransportationRouteFragment.hideTransportationRouteLayers = () => { routeHides.push(true); };

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   await updater.updateMap('today', null);
   assert.deepEqual(deps.rendered.at(Position.LAST), []);
   assert.ok(routeHides.length >= 1);
   assert.ok(pathClears.length >= 1);
});


test('Test_CreateMapUpdater_TestItineraryMode_ExpectPathAndRoute', async () => {
   const deps = _createUpdaterDeps();
   const shownRoutes = [];
   const pathRenders = [];
   const focusCalls = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalResolveRoute = LayerRequest.resolveItineraryTransportationRouteMarkers;
   const originalBuildRows = LayerRequest.buildItineraryRows;
   const originalShowRoute = TransportationRouteFragment.showTransportationRouteMarkers;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;
   const originalResolvePath = ItineraryPathModel.resolveItineraryPath;
   const originalRenderPath = ItineraryPathFragment.renderItineraryPathOverlay;
   const originalSchedule = FocusRequest.scheduleFocusRequest;

   DateContext.buildMapDateContext = async () => ({ month: 'JUN', day: 1, year: 2026 });
   LayerRequest.resolveItineraryTransportationRouteMarkers = () => ({
      route: 'summer',
      markerSequences: [[1, 2]],
   });
   LayerRequest.buildItineraryRows = () => ([{ type: 'animal', species: 'Lion' }]);
   TransportationRouteFragment.showTransportationRouteMarkers = (route, sequences) => {
      shownRoutes.push([route, sequences]);
   };
   TransportationRouteFragment.hideTransportationRouteLayers = () => {};
   ItineraryPathModel.resolveItineraryPath = () => ({ path: true });
   ItineraryPathFragment.renderItineraryPathOverlay = (path) => { pathRenders.push(path); };
   FocusRequest.scheduleFocusRequest = (...args) => focusCalls.push(args);

   using cleanup = deferCleanup(() => {
      DateContext.buildMapDateContext = originalBuildDate;
      LayerRequest.resolveItineraryTransportationRouteMarkers = originalResolveRoute;
      LayerRequest.buildItineraryRows = originalBuildRows;
      TransportationRouteFragment.showTransportationRouteMarkers = originalShowRoute;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
      ItineraryPathModel.resolveItineraryPath = originalResolvePath;
      ItineraryPathFragment.renderItineraryPathOverlay = originalRenderPath;
      FocusRequest.scheduleFocusRequest = originalSchedule;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   await updater.updateMap('today', null, {
      itinerary: { animals: [] },
      focus: { type: 'animal' },
   });

   assert.deepEqual(shownRoutes, [['summer', [[1, 2]]]]);
   assert.deepEqual(deps.rendered.at(Position.LAST), [{ type: 'animal', species: 'Lion' }]);
   assert.deepEqual(pathRenders, [{ path: true }]);
   assert.equal(focusCalls.length, 1);

   LayerRequest.resolveItineraryTransportationRouteMarkers = () => null;
   const hides = [];
   TransportationRouteFragment.hideTransportationRouteLayers = () => hides.push(true);
   await updater.updateMap('today', null, { itinerary: { animals: [] } });
   assert.equal(hides.length, 1);
});


test('Test_CreateMapUpdater_TestItineraryFailure_ExpectCleared', async () => {
   const deps = _createUpdaterDeps();
   const originalBuildDate = DateContext.buildMapDateContext;
   const originalResolveRoute = LayerRequest.resolveItineraryTransportationRouteMarkers;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalWarn = console.warn;
   const warnings = [];

   DateContext.buildMapDateContext = async () => ({ month: 'JUN', day: 1, year: 2026 });
   LayerRequest.resolveItineraryTransportationRouteMarkers = () => {
      throw new Error('route boom');
   };
   TransportationRouteFragment.hideTransportationRouteLayers = () => {};
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   console.warn = (...args) => warnings.push(args);

   using cleanup = deferCleanup(() => {
      DateContext.buildMapDateContext = originalBuildDate;
      LayerRequest.resolveItineraryTransportationRouteMarkers = originalResolveRoute;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      console.warn = originalWarn;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   await updater.updateMap('today', null, { itinerary: { animals: [] } });
   assert.deepEqual(deps.rendered.at(Position.LAST), []);
   assert.equal(warnings.length, 1);
});


test('Test_CreateMapUpdater_TestPendingAndFocusHelpers_ExpectDeferredAndDirect', async () => {
   const deps = _createUpdaterDeps({
      focus: {
         focus: () => false,
      },
   });
   const dateCalls = [];
   const directFocus = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalNormalize = FocusRequest.normalizeSearchFocusRequest;
   const originalResolveDeep = FocusRequest.resolveDeepLinkFocus;
   const originalSchedule = FocusRequest.scheduleFocusRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;

   DateContext.buildMapDateContext = async (preset, dateStr) => {
      dateCalls.push([preset, dateStr]);
      return { month: 'JUN', day: 1, year: 2026 };
   };
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = () => ({
      ctx: {},
      selectedTypes: ['animal'],
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   TransportationRouteFragment.hideTransportationRouteLayers = () => {};
   FocusRequest.normalizeSearchFocusRequest = (payload) => payload?.ok ? payload.focus : null;
   FocusRequest.resolveDeepLinkFocus = (payload) => payload?.resolved || null;
   FocusRequest.scheduleFocusRequest = (...args) => directFocus.push(args);

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      FocusRequest.normalizeSearchFocusRequest = originalNormalize;
      FocusRequest.resolveDeepLinkFocus = originalResolveDeep;
      FocusRequest.scheduleFocusRequest = originalSchedule;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
   });

   const updater = MapUpdater.createMapUpdater({
      ...deps,
      sources: {
         animal: {
            fetch: async () => SourceHelper.setSourceRows(deps.store, 'animal', [
               { species: 'Lion', type: 'animal' },
            ]),
         },
      },
      getSelectedTypes: () => ['animal', 'missing'],
   });

   assert.equal(updater.refetchWithCurrentControls({ pending: true }), null);
   updater.focusFromSearchRow({ ok: false });
   updater.focusFromDeepLink({ resolved: null });

   await updater.updateMap('today', VisitDateValidator.isoDateString(2026, 6, 1), null);
   assert.equal(dateCalls.length, 1);

   const searchResult = updater.focusFromSearchRow({
      ok: true,
      focus: { type: 'animal', row: { species: TestPlaces.animals.AMUR_TIGER } },
   });
   assert.ok(searchResult);
   await searchResult;

   const direct = updater.focusFromDeepLink({
      resolved: {
         mode: 'direct',
         focusRequest: { type: 'animal' },
      },
   });
   assert.equal(direct, null);
   assert.deepEqual(directFocus.at(Position.LAST)[Position.SECOND], { type: 'animal' });

   const refetchDeep = updater.focusFromDeepLink({
      resolved: {
         mode: 'refetch',
         focusRequest: { type: 'restaurant' },
      },
   });
   assert.ok(refetchDeep);
   await refetchDeep;
});


test('Test_CreateMapUpdater_TestMissingSource_ExpectStoredRows', async () => {
   const deps = _createUpdaterDeps({
      sources: {},
      getSelectedTypes: () => ['animal'],
   });

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;

   DateContext.buildMapDateContext = async () => ({ month: 'JUN', day: 1, year: 2026 });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = () => ({
      ctx: {},
      selectedTypes: ['animal'],
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   await updater.updateMap('today', null);
   assert.deepEqual(deps.rendered.at(Position.LAST), [
      { species: STORED_LION, type: 'animal' },
   ]);
});


test('Test_UpdateMap_TestLayerFetchFailsAfterLoadedView_ExpectPreviousViewKept', async () => {
   let offline = false;
   const deps = _createUpdaterDeps({
      sources: {
         animal: {
            fetch: async () => {
               if (offline) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return [{ species: FETCHED_LION, type: 'animal' }];
            },
         },
      },
      getSelectedTypes: () => ['animal'],
   });
   const dateContexts = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: options.dateCtx,
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
   });

   const updater = MapUpdater.createMapUpdater({
      ...deps,
      onDateContextChange: (ctx) => dateContexts.push(ctx),
   });
   const specificDay = Strings.map.presetIds.specificDay;
   const summer = Strings.map.presetIds.summer;

   assert.equal(await updater.updateMap(specificDay, VisitDateValidator.isoDateString(2026, 6, 15)), true);

   offline = true;
   assert.equal(await updater.updateMap(summer, VisitDateValidator.isoDateString(2026, 6, 15)), false);
   const previousDate = { preset: specificDay, dateStr: VisitDateValidator.isoDateString(2026, 6, 15) };
   assert.deepEqual(dateContexts, [
      previousDate,
      { preset: summer, dateStr: VisitDateValidator.isoDateString(2026, 6, 15) },
   ]);

   await updater.refetchWithCurrentControls(null);
   assert.deepEqual(dateContexts.at(Position.LAST), previousDate);
   assert.equal(dateContexts.length, 3);
});


test('Test_UpdateMap_TestLayerFetchFailsOnFirstLoad_ExpectFailure', async () => {
   const deps = _createUpdaterDeps({
      sources: {
         animal: {
            fetch: async () => {
               throw new TypeError(FAILED_TO_FETCH);
            },
         },
      },
      getSelectedTypes: () => ['animal'],
   });

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: options.dateCtx,
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};

   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};

   using cleanup = deferCleanup(() => {
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
   });

   const updater = MapUpdater.createMapUpdater(deps);

   assert.equal(await updater.updateMap(Strings.map.presetIds.specificDay, VisitDateValidator.isoDateString(2026, 6, 15)), false);
});


test('Test_FocusFromDeepLink_TestFirstLoadFailsThenSucceeds_ExpectFocusAppliedOnSuccess', async () => {
   let offline = true;
   const deps = _createUpdaterDeps({
      sources: {
         animal: {
            fetch: async () => {
               if (offline) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return [{ species: FETCHED_LION, type: 'animal' }];
            },
         },
      },
      getSelectedTypes: () => ['animal'],
   });
   const focusCalls = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalSchedule = FocusRequest.scheduleFocusRequest;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: options.dateCtx,
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   FocusRequest.scheduleFocusRequest = (focus, request) => focusCalls.push(request);

   using cleanup = deferCleanup(() => {
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      FocusRequest.scheduleFocusRequest = originalSchedule;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   const specificDay = Strings.map.presetIds.specificDay;
   const visitDate = VisitDateValidator.isoDateString(2026, 6, 15);

   updater.focusFromDeepLink({ species: FETCHED_LION });
   assert.equal(await updater.updateMap(specificDay, visitDate), false);
   const failedLoadFocusCalls = focusCalls.length;

   offline = false;
   assert.equal(await updater.updateMap(specificDay, visitDate), true);
   assert.deepEqual(focusCalls.slice(failedLoadFocusCalls), [{
      type: ItemType.ANIMAL,
      row: {
         type: ItemType.ANIMAL,
         species: FETCHED_LION,
         exhibit: null,
      },
   }]);

   const loadedFocusCalls = focusCalls.length;
   await updater.updateMap(specificDay, visitDate);
   assert.deepEqual(focusCalls.slice(loadedFocusCalls).filter((request) => request), []);
});


test('Test_UpdateMap_TestFirstLoadFailsThenSucceeds_ExpectToastHeldUntilSuccess', async () => {
   let offline = true;
   const deps = _createUpdaterDeps({
      sources: {
         animal: {
            fetch: async () => {
               if (offline) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return [{ species: FETCHED_LION, type: 'animal' }];
            },
         },
      },
      getSelectedTypes: () => ['animal'],
   });
   const calls = [];

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHold = ConnectionStatus.holdUntilSuccess;
   const originalRelease = ConnectionStatus.releaseAfterSuccess;

   DateContext.buildMapDateContext = async (preset, dateStr) => ({ preset, dateStr });
   ClosedExhibitFragment.fetchClosedExhibits = async () => [];
   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: options.dateCtx,
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   ConnectionStatus.holdUntilSuccess = () => calls.push('hold');
   ConnectionStatus.releaseAfterSuccess = () => calls.push('release');

   using cleanup = deferCleanup(() => {
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      ConnectionStatus.holdUntilSuccess = originalHold;
      ConnectionStatus.releaseAfterSuccess = originalRelease;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   const specificDay = Strings.map.presetIds.specificDay;
   const visitDate = VisitDateValidator.isoDateString(2026, 6, 15);

   assert.equal(await updater.updateMap(specificDay, visitDate), false);
   assert.deepEqual(calls, ['hold']);

   offline = false;
   assert.equal(await updater.updateMap(specificDay, visitDate), true);
   assert.deepEqual(calls, ['hold', 'release']);

   offline = true;
   assert.equal(await updater.updateMap(Strings.map.presetIds.summer, visitDate), false);
   assert.deepEqual(calls, ['hold', 'release']);
});


test('Test_UpdateMap_TestOfflineSwitch_ExpectClosedExhibitOverlaysKept', async () => {
   const setup = _setupClosedExhibitUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.winter, null);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);

   setup.state.closedExhibitsFail = true;
   setup.state.layersFail = true;

   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), false);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);
   assert.equal(
      await setup.updater.updateMap(Strings.map.presetIds.specificDay, VisitDateValidator.isoDateString(2026, 6, 15)),
      false
   );
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);
});


test('Test_UpdateMap_TestLayerFailsAfterClosedExhibitsLoad_ExpectClosedExhibitOverlaysKept', async () => {
   const setup = _setupClosedExhibitUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.winter, null);

   setup.state.closedExhibits = [CLOSED_MALAYAN_WOODS];
   setup.state.layersFail = true;

   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), false);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);
   assert.deepEqual(setup.duringLayerFetch.at(Position.LAST), [CLOSED_AFRICAN_RAINFOREST]);
});


test('Test_UpdateMap_TestClosedExhibitsFail_ExpectPreviousMapAndOverlaysKept', async () => {
   const setup = _setupClosedExhibitUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.winter, null);

   setup.state.closedExhibitsFail = true;

   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), false);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);
});


test('Test_UpdateMap_TestSuccessfulSwitch_ExpectClosedExhibitOverlaysReplaced', async () => {
   const setup = _setupClosedExhibitUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.winter, null);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);

   setup.state.closedExhibits = [CLOSED_MALAYAN_WOODS];
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), true);
   assert.deepEqual(setup.visible(), [CLOSED_MALAYAN_WOODS]);

   setup.state.closedExhibitsFail = true;
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.winter, null), false);
   assert.deepEqual(setup.visible(), [CLOSED_MALAYAN_WOODS]);

   setup.state.closedExhibitsFail = false;
   setup.state.closedExhibits = [];
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.winter, null), true);
   assert.deepEqual(setup.visible(), []);
});


test('Test_UpdateMap_TestFirstLoadClosedExhibitsFail_ExpectToastAndDeepLinkHeldUntilSuccess', async () => {
   const setup = _setupClosedExhibitUpdater();
   using cleanup = deferCleanup(setup.cleanup);
   const toastCalls = [];
   const focusCalls = [];
   const originalHold = ConnectionStatus.holdUntilSuccess;
   const originalRelease = ConnectionStatus.releaseAfterSuccess;
   const originalSchedule = FocusRequest.scheduleFocusRequest;

   ConnectionStatus.holdUntilSuccess = () => toastCalls.push('hold');
   ConnectionStatus.releaseAfterSuccess = () => toastCalls.push('release');
   FocusRequest.scheduleFocusRequest = (focus, request) => {
      if (request) {
         focusCalls.push(request.row.species);
      }
   };
   using statusCleanup = deferCleanup(() => {
      ConnectionStatus.holdUntilSuccess = originalHold;
      ConnectionStatus.releaseAfterSuccess = originalRelease;
      FocusRequest.scheduleFocusRequest = originalSchedule;
   });

   setup.state.closedExhibitsFail = true;
   setup.updater.focusFromDeepLink({ species: FETCHED_LION });
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.winter, null), false);
   assert.deepEqual(toastCalls, ['hold']);
   assert.deepEqual(setup.visible(), []);

   setup.state.closedExhibitsFail = false;
   focusCalls.length = 0;
   assert.equal(await setup.updater.refetchWithCurrentControls(null), true);
   assert.deepEqual(toastCalls, ['hold', 'release']);
   assert.deepEqual(focusCalls, [FETCHED_LION]);
   assert.deepEqual(setup.visible(), [CLOSED_AFRICAN_RAINFOREST]);
});


test('Test_UpdateMap_TestOfflinePresetSwitch_ExpectZoomobileRouteKept', async () => {
   const setup = _setupRouteUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.specificDay, VisitDateValidator.isoDateString(2026, 12, 31)), true);
   assert.equal(setup.visibleRoute(), 'winter');

   setup.state.offline = true;
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), false);
   assert.equal(setup.visibleRoute(), 'winter');
});


test('Test_UpdateMap_TestLayerFailsAfterRouteLoads_ExpectZoomobileRouteKept', async () => {
   const setup = _setupRouteUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.specificDay, VisitDateValidator.isoDateString(2026, 12, 31));
   assert.equal(setup.visibleRoute(), 'winter');

   setup.state.route = 'summer';
   setup.state.layersFail = true;
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), false);
   assert.equal(setup.visibleRoute(), 'winter');
});


test('Test_UpdateMap_TestSuccessfulSwitch_ExpectZoomobileRouteReplaced', async () => {
   const setup = _setupRouteUpdater();
   using cleanup = deferCleanup(setup.cleanup);

   await setup.updater.updateMap(Strings.map.presetIds.specificDay, VisitDateValidator.isoDateString(2026, 12, 31));
   assert.equal(setup.visibleRoute(), 'winter');

   setup.state.route = 'summer';
   assert.equal(await setup.updater.updateMap(Strings.map.presetIds.summer, null), true);
   assert.equal(setup.visibleRoute(), 'summer');
});


test('Test_UpdateMap_TestFailedFilterChange_ExpectMarkersKept', async () => {
   let selectedTypes = [ItemType.ANIMAL];
   let offline = false;
   const deps = _createUpdaterDeps({
      sources: {
         animal: {
            fetch: async () => {
               if (offline) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return SourceHelper.setSourceRows(deps.store, 'animal', [
                  { species: FETCHED_LION, type: 'animal' },
               ]);
            },
         },
         restaurant: {
            fetch: async () => {
               if (offline) {
                  throw new TypeError(FAILED_TO_FETCH);
               }

               return SourceHelper.setSourceRows(deps.store, 'restaurant', [
                  { name: STORED_PEAKS, type: 'restaurant' },
               ]);
            },
         },
      },
      getSelectedTypes: () => selectedTypes,
   });

   const originalBuildDate = DateContext.buildMapDateContext;
   const originalClosed = ClosedExhibitFragment.fetchClosedExhibits;
   const originalSetClosed = ClosedExhibitFragment.setClosedExhibitOverlaysVisible;
   const originalBuildLayer = LayerRequest.buildLayerRequest;
   const originalClearPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalHideRoute = TransportationRouteFragment.hideTransportationRouteLayers;

   DateContext.buildMapDateContext = async () => ({ month: 'JUN', day: 15, year: 2026 });
   ClosedExhibitFragment.fetchClosedExhibits = async () => {
      if (offline) {
         throw new TypeError(FAILED_TO_FETCH);
      }

      return [];
   };
   ClosedExhibitFragment.setClosedExhibitOverlaysVisible = () => {};
   LayerRequest.buildLayerRequest = (options) => ({
      ctx: { transportationRoute: 'none' },
      selectedTypes: options.selectedTypes,
   });
   ItineraryPathFragment.clearItineraryPathOverlay = () => {};
   TransportationRouteFragment.hideTransportationRouteLayers = () => {};

   using cleanup = deferCleanup(() => {
      DateContext.buildMapDateContext = originalBuildDate;
      ClosedExhibitFragment.fetchClosedExhibits = originalClosed;
      ClosedExhibitFragment.setClosedExhibitOverlaysVisible = originalSetClosed;
      LayerRequest.buildLayerRequest = originalBuildLayer;
      ItineraryPathFragment.clearItineraryPathOverlay = originalClearPath;
      TransportationRouteFragment.hideTransportationRouteLayers = originalHideRoute;
   });

   const updater = MapUpdater.createMapUpdater(deps);
   assert.equal(await updater.updateMap('today', null), true);
   const shown = deps.rendered.at(Position.LAST);
   assert.deepEqual(shown, [{ species: FETCHED_LION, type: 'animal' }]);

   offline = true;
   selectedTypes = [];
   assert.equal(await updater.refetchWithCurrentControls(null), false);
   assert.equal(deps.rendered.length, 1);
   assert.deepEqual(deps.rendered.at(Position.LAST), shown);

   selectedTypes = [ItemType.ANIMAL, ItemType.RESTAURANT];
   assert.equal(await updater.refetchWithCurrentControls(null), false);
   assert.equal(deps.rendered.length, 1);
   assert.deepEqual(deps.rendered.at(Position.LAST), shown);
});
