from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_stop import ENTRANCE_ITEM_KEY
from api.itinerary.routing.itinerary_walk_route_builder import ItineraryWalkRouteBuilder
from api.itinerary.routing.transit_ride_endpoint import TransitRideEndpoint
from api.itinerary.routing.walk_route_anchor import WalkRouteAnchor
from api.itinerary.routing.walk_route_anchor_builder import WalkRouteAnchorBuilder
from api.itinerary.schedule_item_key_separator import ScheduleItemKeySeparator
from api.itinerary.transportation_schedule_item_key import TransportationScheduleItemKey
from api.models import Animal
from api.models import Itinerary
from api.shared.date_values import DateValues
from api.shared.enums import Position, ScheduleItemKind
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.data_access.walk_graph_provider import WalkGraphProvider
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.domain.walk_graph_node import WalkGraphNode
from api.walk_graph.representative_walk_node_resolver import RepresentativeWalkNodeResolver
from api.walk_graph.shortest_path_calculator import ShortestPathCalculator
from api.walk_graph.viewing_walk_node_id_resolver import ViewingWalkNodeIdResolver

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )

ENTRANCE_NODE_ID = 'n-1'
LION_WALK_NODE_ID = 'n-2'
MULTI_NODE_FIRST_ID = 'n-a'
MULTI_NODE_SECOND_ID = 'n-b'
MISSING_NODE_ID = 'missing'
ONBOARD_TIME = DateValues.display_time_string( time( 10, 0 ) )
OFFBOARD_TIME = DateValues.display_time_string( time( 10, 20 ) )
ANIMAL_START_TIME = DateValues.display_time_string( time( 10, 30 ) )
ANIMAL_END_TIME = DateValues.add_minutes_to_time( ANIMAL_START_TIME, 30 )
UNRESOLVED_ANIMAL_END_TIME = DateValues.display_time_string( time( 11, 30 ) )
ZOOMOBILE_TRANSIT_RIDE_KEY = TransportationScheduleItemKey(
   name=TransportationName.ZOOMOBILE,
   added_as_attraction=False ).to_wire()
ZOOMOBILE_MAIN_STOP_KEY = (
   f'{ ZOOMOBILE_TRANSIT_RIDE_KEY }'
   f'{ ScheduleItemKeySeparator.VALUE }'
   f'Main'
)
ZOOMOBILE_CANADA_STOP_KEY = (
   f'{ ZOOMOBILE_TRANSIT_RIDE_KEY }'
   f'{ ScheduleItemKeySeparator.VALUE }'
   f'Canada'
)


def _node( node_id: str, x_px: float, y_px: float ) -> WalkGraphNode:
   return {
      'id': node_id,
      'x': x_px / 100.0,
      'y': y_px / 100.0,
      'x_px': x_px,
      'y_px': y_px,
   }


TEST_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': ENTRANCE_NODE_ID,
   'nodes': [
      _node( ENTRANCE_NODE_ID, 0.0, 0.0 ),
      _node( LION_WALK_NODE_ID, 10.0, 0.0 ),
   ],
   'edges': [
      { 'from': ENTRANCE_NODE_ID, 'to': LION_WALK_NODE_ID, 'length_px': 10.0 },
      { 'from': LION_WALK_NODE_ID, 'to': ENTRANCE_NODE_ID, 'length_px': 10.0 },
   ],
}

UNSCHEDULED_LION = Animal(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   enclosure_type=TestPlaces.enclosures.OUTDOOR,
   x_coord=10.0,
   y_coord=0.0,
)

SCHEDULED_LION = Animal(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   enclosure_type=TestPlaces.enclosures.OUTDOOR,
   x_coord=10.0,
   y_coord=0.0,
   start_time=ONBOARD_TIME,
   end_time=ANIMAL_START_TIME,
)


def _clear_walk_graph_provider_cache() -> None:
   WalkGraphProvider.fetch.cache_clear()


def _itinerary( *animals: Animal ) -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=list( animals ),
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )


def _lion_item_key( animal: Animal ) -> str:
   return ViewingSpotNameKey.wire(
      species=animal.species,
      exhibit=animal.exhibit,
      enclosure_name=animal.enclosure_name )


@pytest.fixture
def stub_walk_graph( monkeypatch: pytest.MonkeyPatch ) -> None:
   _clear_walk_graph_provider_cache()
   monkeypatch.setattr( WalkGraphProvider, 'fetch', lambda: TEST_GRAPH )
   monkeypatch.setattr(
      ViewingWalkNodeIdResolver,
      'resolve',
      lambda *args, **kwargs: LION_WALK_NODE_ID )
   yield


def Test_Build_TestUnscheduledStopsOnly_ExpectEmptyRoute(
      stub_walk_graph: None ) -> None:
   itinerary = _itinerary( UNSCHEDULED_LION )

   walk_route = ItineraryWalkRouteBuilder.build( itinerary )

   assert walk_route == ItineraryWalkRouteBuilder.empty()


def Test_Build_TestScheduledAnimal_ExpectRoundTripRoute(
      stub_walk_graph: None ) -> None:
   itinerary = _itinerary( SCHEDULED_LION )
   animal_item_key = _lion_item_key( SCHEDULED_LION )

   walk_route = ItineraryWalkRouteBuilder.build( itinerary )

   first_leg = walk_route.legs[ Position.FIRST ]
   second_leg = walk_route.legs[ Position.SECOND ]
   assert [ stop.item_key for stop in walk_route.stops ] == [
      ENTRANCE_ITEM_KEY,
      animal_item_key,
      ENTRANCE_ITEM_KEY,
   ]
   assert first_leg.from_item_key == ENTRANCE_ITEM_KEY
   assert first_leg.to_item_key == animal_item_key
   assert second_leg.from_item_key == animal_item_key
   assert second_leg.to_item_key == ENTRANCE_ITEM_KEY
   assert len( walk_route.points ) == (
      len( first_leg.node_ids )
      + len( second_leg.node_ids )
      + Position.LAST
   )
   assert walk_route.points[ Position.FIRST ].node_id == first_leg.node_ids[ Position.FIRST ]
   assert walk_route.points[ Position.LAST ].node_id == second_leg.node_ids[ Position.LAST ]
   assert all(
      point.x_px >= 0 and point.y_px >= 0
      for point in walk_route.points )


def Test_Build_TestTransitRideGap_ExpectStopsWithoutLeg(
      stub_walk_graph: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   entrance = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ENTRANCE,
      item_key=ENTRANCE_ITEM_KEY,
      walk_node_ids=[ ENTRANCE_NODE_ID ],
      start_time=ARRIVAL_TIME,
      end_time=ARRIVAL_TIME )
   onboard = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.TRANSPORTATION,
      item_key=ZOOMOBILE_MAIN_STOP_KEY,
      walk_node_ids=[ LION_WALK_NODE_ID ],
      start_time=ONBOARD_TIME,
      end_time=ONBOARD_TIME,
      transit_ride_key=ZOOMOBILE_TRANSIT_RIDE_KEY,
      transit_endpoint=TransitRideEndpoint.ONBOARDING )
   offboard = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.TRANSPORTATION,
      item_key=ZOOMOBILE_CANADA_STOP_KEY,
      walk_node_ids=[ LION_WALK_NODE_ID ],
      start_time=OFFBOARD_TIME,
      end_time=OFFBOARD_TIME,
      transit_ride_key=ZOOMOBILE_TRANSIT_RIDE_KEY,
      transit_endpoint=TransitRideEndpoint.OFFBOARDING )
   animal = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=_lion_item_key( SCHEDULED_LION ),
      walk_node_ids=[ LION_WALK_NODE_ID ],
      start_time=ANIMAL_START_TIME,
      end_time=ANIMAL_END_TIME )
   monkeypatch.setattr(
      WalkRouteAnchorBuilder,
      'build',
      lambda itinerary: [ entrance, onboard, offboard, animal ] )
   monkeypatch.setattr(
      'api.itinerary.routing.itinerary_walk_route_builder.TransitStationRideGapChecker.is_gap',
      lambda previous, nxt: (
         previous.transit_endpoint == TransitRideEndpoint.ONBOARDING
         and nxt.transit_endpoint == TransitRideEndpoint.OFFBOARDING ) )
   itinerary = _itinerary( SCHEDULED_LION )

   walk_route = ItineraryWalkRouteBuilder.build( itinerary )

   assert any(
      stop.item_key == offboard.item_key
      for stop in walk_route.stops )
   assert all(
      leg.from_item_key != onboard.item_key
      or leg.to_item_key != offboard.item_key
      for leg in walk_route.legs )


def Test_Build_TestUnresolvedAnchorNode_ExpectSkipped(
      stub_walk_graph: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   animal_item_key = _lion_item_key( SCHEDULED_LION )
   entrance = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ENTRANCE,
      item_key=ENTRANCE_ITEM_KEY,
      walk_node_ids=[ ENTRANCE_NODE_ID ],
      start_time=ARRIVAL_TIME,
      end_time=ARRIVAL_TIME )
   empty_anchor = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=ViewingSpotNameKey.wire(
         species='Missing',
         exhibit='Exhibit',
         enclosure_name=TestPlaces.enclosures.OUTDOOR ),
      walk_node_ids=[],
      start_time=ONBOARD_TIME,
      end_time=ANIMAL_START_TIME )
   animal = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=animal_item_key,
      walk_node_ids=[ LION_WALK_NODE_ID ],
      start_time=ANIMAL_END_TIME,
      end_time=UNRESOLVED_ANIMAL_END_TIME )
   monkeypatch.setattr(
      WalkRouteAnchorBuilder,
      'build',
      lambda itinerary: [ entrance, empty_anchor, animal ] )
   itinerary = _itinerary( SCHEDULED_LION )

   walk_route = ItineraryWalkRouteBuilder.build( itinerary )

   assert [ stop.item_key for stop in walk_route.stops ][ :Position.THIRD ] == [
      entrance.item_key,
      animal.item_key,
   ]


def Test_Build_TestMissingShortestPath_ExpectEmptyWhenNoLegs(
      stub_walk_graph: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ShortestPathCalculator,
      'find',
      lambda *args, **kwargs: None )
   itinerary = _itinerary( SCHEDULED_LION )

   walk_route = ItineraryWalkRouteBuilder.build( itinerary )

   assert walk_route == ItineraryWalkRouteBuilder.empty()


def Test_ResolveWalkRouteAnchorNodeId_TestMultiNodeAnimal_ExpectRepresentative(
      stub_walk_graph: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   walk_node_ids = [ MULTI_NODE_FIRST_ID, MULTI_NODE_SECOND_ID ]
   captured: dict[ str, object ] = {}

   def resolve(
         walk_graph: WalkGraph,
         from_node_id: str,
         resolved_walk_node_ids: list[ str ] ) -> str:
      captured[ 'from_node_id' ] = from_node_id
      captured[ 'walk_node_ids' ] = list( resolved_walk_node_ids )
      return resolved_walk_node_ids[ Position.SECOND ]

   monkeypatch.setattr( RepresentativeWalkNodeResolver, 'resolve', resolve )
   anchor = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ANIMAL,
      item_key=_lion_item_key( SCHEDULED_LION ),
      walk_node_ids=walk_node_ids,
      start_time=SCHEDULED_LION.start_time,
      end_time=SCHEDULED_LION.end_time )

   node_id = ItineraryWalkRouteBuilder._resolve_walk_route_anchor_node_id(
      TEST_GRAPH,
      from_node_id=ENTRANCE_NODE_ID,
      anchor=anchor )

   assert node_id == walk_node_ids[ Position.SECOND ]
   assert captured[ 'from_node_id' ] == ENTRANCE_NODE_ID
   assert captured[ 'walk_node_ids' ] == walk_node_ids


def Test_WalkRoutePointsFromNodeIds_TestMissingNode_ExpectSkipped() -> None:
   nodes_by_id = {
      ENTRANCE_NODE_ID: TEST_GRAPH[ 'nodes' ][ Position.FIRST ],
      LION_WALK_NODE_ID: TEST_GRAPH[ 'nodes' ][ Position.SECOND ],
   }
   node_ids = [ ENTRANCE_NODE_ID, MISSING_NODE_ID, LION_WALK_NODE_ID ]

   points = ItineraryWalkRouteBuilder._walk_route_points_from_node_ids(
      node_ids,
      nodes_by_id )

   assert [ point.node_id for point in points ] == [
      ENTRANCE_NODE_ID,
      LION_WALK_NODE_ID,
   ]


def Test_ResolveWalkRouteAnchorNodeId_TestMultiNodeNonAnimal_ExpectRepresentative(
      stub_walk_graph: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   walk_node_ids = [ MULTI_NODE_FIRST_ID, MULTI_NODE_SECOND_ID ]
   monkeypatch.setattr(
      RepresentativeWalkNodeResolver,
      'resolve',
      lambda walk_graph, from_node_id, resolved_walk_node_ids: (
         resolved_walk_node_ids[ Position.FIRST ] ) )
   anchor = WalkRouteAnchor(
      schedule_item_kind=ScheduleItemKind.ATTRACTION,
      item_key=TestPlaces.attractions.SPLASH_ISLAND,
      walk_node_ids=walk_node_ids,
      start_time=SCHEDULED_LION.start_time,
      end_time=SCHEDULED_LION.end_time )

   node_id = ItineraryWalkRouteBuilder._resolve_walk_route_anchor_node_id(
      TEST_GRAPH,
      from_node_id=ENTRANCE_NODE_ID,
      anchor=anchor )

   assert node_id == walk_node_ids[ Position.FIRST ]
