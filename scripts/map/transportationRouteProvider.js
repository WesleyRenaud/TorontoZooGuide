import { ItemType } from '../shared/enums/itemType.js';
import { SourceHelper } from './sourceHelper.js';
import { TransportationRouteSourceFactory } from './transportationRouteSourceFactory.js';

export class TransportationRouteProvider {
   static createTransportationRouteSource(
      store,
      {
         fetchTransportationRoute,
      } = {}
   ) {
      return TransportationRouteSourceFactory.createNoCacheSource(async (ctx) => {
         if (ctx.transportationRoute === 'none') {
            TransportationRouteSourceFactory.clearTransportationRouteRows(store);
            store.transportationRouteLayer = null;
            return [];
         }

         const {
            route,
            transportationStations,
         } = await fetchTransportationRoute(TransportationRouteSourceFactory.buildDatePayload(ctx, {
            transportationRoute: ctx.transportationRoute,
            transportationStationsToInclude: ctx.transportationStationsToInclude,
         }));

         store.transportationRouteLayer = route;

         const stations = TransportationRouteSourceFactory.normalizeTransportationStations(transportationStations);
         SourceHelper.setSourceRows(store, ItemType.TRANSPORTATION_STATION, stations);
         SourceHelper.setSourceRows(store, ItemType.TRANSPORTATION_ROUTE, stations);

         return stations;
      });
   }
}
