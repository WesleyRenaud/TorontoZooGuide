from __future__ import annotations

from contextlib import closing
from datetime import date
from datetime import time
import sqlite3

import pytest

from api.animals.coordinators.animal_coordinator import AnimalCoordinator
from api.attractions.coordinators.attraction_coordinator import AttractionCoordinator
from api.guardians.coordinators.guardians_coordinator import GuardiansCoordinator
from api.itinerary.data_access.itinerary_provider import ItineraryProvider
from api.itinerary.data_access.itinerary_walk_route_provider import ItineraryWalkRouteProvider
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_stop import ENTRANCE_ITEM_KEY
from api.itinerary.routing.itinerary_walk_route import ItineraryWalkRoute
from api.itinerary.routing.itinerary_walk_route_builder import ItineraryWalkRouteBuilder
from api.itinerary.routing.itinerary_walk_route_persister import ItineraryWalkRoutePersister
from api.itinerary.routing.itinerary_walk_route_stop import ItineraryWalkRouteStop
from api.itinerary.routing.walk_route_point import WalkRoutePoint
from api.itinerary.scheduling.items.itinerary_schedule_context_builder import ItineraryScheduleContextBuilder
from api.shared.date_values import DateValues
from api.shared.enums import ScheduleItemKind
from api.wild_encounters.coordinators.wild_encounter_coordinator import WildEncounterCoordinator


ENTRANCE_WALK_NODE_ID = 'n-1'
BUILT_ROUTE = ItineraryWalkRoute(
   stops=[
      ItineraryWalkRouteStop(
         schedule_item_kind=ScheduleItemKind.ENTRANCE,
         item_key=ENTRANCE_ITEM_KEY,
         walk_node_id=ENTRANCE_WALK_NODE_ID ),
   ],
   legs=[],
   points=[
      WalkRoutePoint(
         node_id=ENTRANCE_WALK_NODE_ID,
         x=0.0,
         y=0.0,
         x_px=0.0,
         y_px=0.0 ),
   ] )

SAVED_ITINERARY = object()
SCHEDULE_CONTEXT = { 'visit_date_temp': 20.0 }
CURRENT_ITINERARY = ItineraryBuilder.build(
   date=DateValues.date_key_string( date( 2026, 6, 20 ) ),
   selected_exhibits=[],
   animals=[],
   attractions=[],
   transportations=[],
   transportation_stations=[],
   guardians_talks=[],
   wild_encounters=[],
   events=[],
   arrival_time=DateValues.display_time_string( time( 9, 30 ) ),
   departure_time=DateValues.display_time_string( time( 17, 0 ) ) )


@pytest.fixture
def stub_itinerary_walk_route_persister_dependencies(
      monkeypatch: pytest.MonkeyPatch ) -> list[ ItineraryWalkRoute ]:
   saved_routes: list[ ItineraryWalkRoute ] = []

   monkeypatch.setattr(
      ItineraryScheduleContextBuilder,
      'build',
      lambda **kwargs: SCHEDULE_CONTEXT )
   monkeypatch.setattr(
      ItineraryProvider,
      'fetch_saved_itinerary',
      lambda conn: SAVED_ITINERARY )
   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: CURRENT_ITINERARY )
   monkeypatch.setattr(
      ItineraryWalkRouteBuilder,
      'build',
      lambda itinerary: BUILT_ROUTE )
   monkeypatch.setattr(
      ItineraryWalkRouteProvider,
      'save_itinerary_walk_route',
      lambda conn, walk_route: saved_routes.append( walk_route ) or True )

   return saved_routes


def Test_RebuildAndPersist_TestSavedItinerary_ExpectBuiltRoutePersisted(
      stub_itinerary_walk_route_persister_dependencies: list[ ItineraryWalkRoute ] ) -> None:
   with closing( sqlite3.connect( ':memory:' ) ) as conn:
      persisted = ItineraryWalkRoutePersister.rebuild_and_persist(
         conn,
         animal_coordinator=AnimalCoordinator,
         attraction_coordinator=AttractionCoordinator,
         guardians_coordinator=GuardiansCoordinator,
         wild_encounter_coordinator=WildEncounterCoordinator )

   assert persisted is True
   assert stub_itinerary_walk_route_persister_dependencies == [ BUILT_ROUTE ]
