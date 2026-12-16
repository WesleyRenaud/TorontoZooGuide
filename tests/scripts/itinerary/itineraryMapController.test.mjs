import assert from 'node:assert/strict';
import test from 'node:test';

import { ItineraryMapController } from '../../../scripts/itinerary/itineraryMapController.js';
import { ItineraryMapControllerBootstrap } from '../../../scripts/itinerary/itineraryMapControllerBootstrap.js';
import { ItineraryPathFragment } from '../../../scripts/map/itineraryPathFragment.js';
import { TransportationRouteFragment } from '../../../scripts/map/transportationRouteFragment.js';
import { deferCleanup } from '../helpers/deferCleanup.mjs';


test('Test_ClearItineraryMapDisplay_TestRuntime_ExpectCleared', () => {
   const renders = [];
   const originalPath = ItineraryPathFragment.clearItineraryPathOverlay;
   const originalRoutes = TransportationRouteFragment.hideTransportationRouteLayers;
   const pathCleared = 'path';
   const routesCleared = 'routes';
   ItineraryPathFragment.clearItineraryPathOverlay = () => { renders.push(pathCleared); };
   TransportationRouteFragment.hideTransportationRouteLayers = () => { renders.push(routesCleared); };
   const runtime = {
      markers: { render: (items) => { renders.push(items); } },
   };

   using cleanup = deferCleanup(() => {
      ItineraryPathFragment.clearItineraryPathOverlay = originalPath;
      TransportationRouteFragment.hideTransportationRouteLayers = originalRoutes;
   });

   ItineraryMapController.clearItineraryMapDisplay(runtime);

   assert.deepEqual(renders, [[], pathCleared, routesCleared]);
});


test('Test_InitItineraryMap_TestRuntime_ExpectCached', () => {
   const originalRuntime = ItineraryMapController.itineraryMapRuntime;
   const originalCreate = ItineraryMapControllerBootstrap.createItineraryMapRuntime;
   const originalBind = ItineraryMapControllerBootstrap.bindItineraryMapEvents;
   const runtimeId = 'runtime';
   ItineraryMapController.itineraryMapRuntime = null;
   ItineraryMapControllerBootstrap.createItineraryMapRuntime = () => ({ id: runtimeId });
   ItineraryMapControllerBootstrap.bindItineraryMapEvents = () => async () => {};
   const originalDocument = globalThis.document;
   globalThis.document = { getElementById: () => null, querySelector: () => null };

   using cleanup = deferCleanup(() => {
      ItineraryMapController.itineraryMapRuntime = originalRuntime;
      ItineraryMapControllerBootstrap.createItineraryMapRuntime = originalCreate;
      ItineraryMapControllerBootstrap.bindItineraryMapEvents = originalBind;
      globalThis.document = originalDocument;
   });

   const first = ItineraryMapController.initItineraryMap();
   const second = ItineraryMapController.initItineraryMap();

   assert.equal(first.id, runtimeId);
   assert.equal(second, first);
});
