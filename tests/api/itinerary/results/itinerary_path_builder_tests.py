from __future__ import annotations

from datetime import time
import sqlite3

import pytest

from api.itinerary.data_access.itinerary_walk_route_provider import ItineraryWalkRouteProvider
from api.itinerary.results.itinerary_path_builder import ItineraryPathBuilder
from api.itinerary.routing.itinerary_walk_route import ItineraryWalkRoute
from api.itinerary.routing.itinerary_walk_route_builder import ItineraryWalkRouteBuilder
from api.itinerary.routing.itinerary_walk_route_stop import ItineraryWalkRouteStop
from api.itinerary.routing.walk_route_leg import WalkRouteLeg
from api.itinerary.routing.walk_route_point import WalkRoutePoint
from api.shared.date_values import DateValues
from api.shared.enums import ScheduleItemKind

AFRICAN_LION_AFRICA_SAVANNA_OUTDOOR = 'African Lion||Africa Savanna||Outdoor'

SAVED_ROUTE = ItineraryWalkRoute(
   stops=[
      ItineraryWalkRouteStop(
         schedule_item_kind=ScheduleItemKind.ENTRANCE,
         item_key='entrance',
         walk_node_id='n-1' ),
      ItineraryWalkRouteStop(
         schedule_item_kind=ScheduleItemKind.ANIMAL,
         item_key=AFRICAN_LION_AFRICA_SAVANNA_OUTDOOR,
         walk_node_id='n-2',
         start_time=DateValues.display_time_string( time( 10, 0 ) ),
         end_time=DateValues.display_time_string( time( 10, 30 ) ) ),
   ],
   legs=[
      WalkRouteLeg(
         from_item_key='entrance',
         to_item_key=AFRICAN_LION_AFRICA_SAVANNA_OUTDOOR,
         from_schedule_item_kind=ScheduleItemKind.ENTRANCE,
         to_schedule_item_kind=ScheduleItemKind.ANIMAL,
         node_ids=[ 'n-1', 'n-2' ],
         travel_time_minutes=5 ),
   ],
   points=[
      WalkRoutePoint(
         node_id='n-1',
         x=0.0,
         y=0.0,
         x_px=0.0,
         y_px=0.0 ),
      WalkRoutePoint(
         node_id='n-2',
         x=10.0,
         y=10.0,
         x_px=10.0,
         y_px=10.0 ),
   ] )


def Test_Build_TestNoConnection_ExpectEmptyPath() -> None:
   conn = None

   path = ItineraryPathBuilder.build( conn )

   assert path == ItineraryWalkRouteBuilder.empty().to_dict()


def Test_Build_TestConnection_ExpectFetchedRoute(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   conn = sqlite3.connect( ':memory:' )
   monkeypatch.setattr(
      ItineraryWalkRouteProvider,
      'fetch_itinerary_walk_route',
      lambda connection: SAVED_ROUTE )

   path = ItineraryPathBuilder.build( conn )

   assert path == SAVED_ROUTE.to_dict()
