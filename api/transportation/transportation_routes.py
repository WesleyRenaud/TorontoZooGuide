from __future__ import annotations

from .controllers.transportation_controller import TransportationController
from ..json_request_handler import PostRouteHandler


class TransportationRoutes():
   ROUTES: dict[ str, PostRouteHandler ] = {
   '/get-transportation-names': TransportationController.get_transportation_names,
   '/get-transportations': TransportationController.get_transportations,
   '/get-transportation-routes': TransportationController.get_transportation_routes,
   '/get-transportation-route': TransportationController.get_transportation_route,
   '/get-transportation-station-names': TransportationController.get_transportation_station_names,
   '/get-closed-transportation-station-options': TransportationController.get_closed_transportation_station_options,
   '/set-transportation-station-closed': TransportationController.set_transportation_station_closed,
   '/set-transportation-station-open': TransportationController.set_transportation_station_open,
   '/set-current-transportation-route': TransportationController.set_current_transportation_route,
}

