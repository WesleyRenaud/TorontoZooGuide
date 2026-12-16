from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_stop import ENTRANCE_ITEM_KEY
from api.itinerary.routing.itinerary_stop import ItineraryStop
from api.itinerary.routing.itinerary_stop_walk_route_sorter import ItineraryStopWalkRouteSorter
from api.itinerary.routing.transit_ride_endpoint import TransitRideEndpoint
from api.itinerary.routing.transportation_station_walk_node_resolver import TransportationStationWalkNodeResolver
from api.itinerary.routing.transportation_walk_node_resolver import TransportationWalkNodeResolver
from api.itinerary.routing.walk_route_anchor_builder import WalkRouteAnchorBuilder
from api.models import Animal
from api.models import Itinerary
from api.models.itinerary_transportation import ItineraryTransportation
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.shared.enums import Position, ScheduleItemKind
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.data_access.walk_graph_provider import WalkGraphProvider
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.domain.walk_graph_node import WalkGraphNode
from api.walk_graph.viewing_walk_node_id_resolver import ViewingWalkNodeIdResolver

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )

VISIT_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )
ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )

MAIN_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
CANADA_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
ENTRANCE_NODE_ID = 'n-1'
LION_WALK_NODE_ID = 'n-2001'
ONBOARD_NODE_ID = 'n-onboard'
OFFBOARD_NODE_ID = 'n-offboard'
ATTRACTION_MODE_START_TIME = DateValues.display_time_string( time( 11, 0 ) )
ATTRACTION_MODE_END_TIME = DateValues.add_minutes_to_time( ATTRACTION_MODE_START_TIME, 30 )

UNSCHEDULED_LION = Animal(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   enclosure_type=TestPlaces.enclosures.OUTDOOR,
   x_coord=50.0,
   y_coord=60.0,
)

SCHEDULED_LION = Animal(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   enclosure_type=TestPlaces.enclosures.OUTDOOR,
   x_coord=50.0,
   y_coord=60.0,
   start_time=TIME_10_00_AM,
   end_time=DateValues.display_time_string( time( 10, 30 ) ),
)

ZOOMOBILE_LEGS = [
   ItineraryTransportationLeg(
      MAIN_STATION,
      CANADA_STATION,
      TIME_10_00_AM,
      DateValues.display_time_string( time( 10, 20 ) ),
      TransportationName.ZOOMOBILE,
      False ),
]

STATION_NODE_IDS = {
   MAIN_STATION: ONBOARD_NODE_ID,
   CANADA_STATION: OFFBOARD_NODE_ID,
}


def _node( node_id: str, x: float, y: float ) -> WalkGraphNode:
   return {
      'id': node_id,
      'x': x,
      'y': y,
      'x_px': x,
      'y_px': y,
   }


TEST_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': ENTRANCE_NODE_ID,
   'nodes': [
      _node( ENTRANCE_NODE_ID, 61.414, 91.366 ),
      _node( LION_WALK_NODE_ID, 50.0, 60.0 ),
   ],
   'edges': [],
}


def _clear_walk_graph_provider_cache() -> None:
   WalkGraphProvider.fetch.cache_clear()


def _itinerary(
      *,
      animals: list[ Animal ] | None = None,
      transportations: list[ ItineraryTransportation ] | None = None ) -> Itinerary:
   return ItineraryBuilder.build(
      date=VISIT_DATE,
      selected_exhibits=[],
      animals=animals or [],
      attractions=[],
      transportations=transportations or [],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=ARRIVAL_TIME,
      departure_time=DEPARTURE_TIME )


def _resolve_station_node( transportation_name: str, station_name: str ) -> str | None:
   return STATION_NODE_IDS.get( station_name )


def _lion_item_key( animal: Animal ) -> str:
   return ViewingSpotNameKey.wire(
      species=animal.species,
      exhibit=animal.exhibit,
      enclosure_name=animal.enclosure_name )


@pytest.fixture
def stub_walk_route_anchor_dependencies( monkeypatch: pytest.MonkeyPatch ) -> None:
   _clear_walk_graph_provider_cache()
   monkeypatch.setattr( WalkGraphProvider, 'fetch', lambda: TEST_GRAPH )
   monkeypatch.setattr(
      ViewingWalkNodeIdResolver,
      'resolve',
      lambda *args, **kwargs: LION_WALK_NODE_ID )
   monkeypatch.setattr(
      TransportationStationWalkNodeResolver,
      'resolve',
      _resolve_station_node )
   yield


def Test_Build_TestUnscheduledAnimal_ExpectEmpty(
      stub_walk_route_anchor_dependencies: None ) -> None:
   itinerary = _itinerary( animals=[ UNSCHEDULED_LION ] )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   assert anchors == []


def Test_Build_TestScheduledAnimal_ExpectEntranceAndAnimalAnchors(
      stub_walk_route_anchor_dependencies: None ) -> None:
   itinerary = _itinerary( animals=[ SCHEDULED_LION ] )
   animal_item_key = _lion_item_key( SCHEDULED_LION )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   assert [ anchor.schedule_item_kind for anchor in anchors ] == [
      ScheduleItemKind.ENTRANCE,
      ScheduleItemKind.ANIMAL,
   ]
   assert anchors[ Position.FIRST ].item_key == ENTRANCE_ITEM_KEY
   assert anchors[ Position.FIRST ].walk_node_ids == [ ENTRANCE_NODE_ID ]
   assert anchors[ Position.SECOND ].item_key == animal_item_key
   assert anchors[ Position.SECOND ].walk_node_ids == [ LION_WALK_NODE_ID ]
   assert anchors[ Position.SECOND ].start_time == SCHEDULED_LION.start_time


def Test_Build_TestTransitRide_ExpectOnboardAndOffboardAnchors(
      stub_walk_route_anchor_dependencies: None ) -> None:
   first_leg = ZOOMOBILE_LEGS[ Position.FIRST ]
   itinerary = _itinerary(
      transportations=[
         ItineraryTransportation(
            name=TransportationName.ZOOMOBILE,
            added_as_attraction=False,
            legs=ZOOMOBILE_LEGS ),
      ] )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   onboarding_anchor = anchors[ Position.SECOND ]
   offboarding_anchor = anchors[ Position.THIRD ]
   assert [ anchor.schedule_item_kind for anchor in anchors ] == [
      ScheduleItemKind.ENTRANCE,
      ScheduleItemKind.TRANSPORTATION,
      ScheduleItemKind.TRANSPORTATION,
   ]
   assert onboarding_anchor.transit_endpoint == TransitRideEndpoint.ONBOARDING
   assert onboarding_anchor.walk_node_ids == [ STATION_NODE_IDS[ first_leg.from_station ] ]
   assert onboarding_anchor.start_time == first_leg.start_time
   assert offboarding_anchor.transit_endpoint == TransitRideEndpoint.OFFBOARDING
   assert offboarding_anchor.walk_node_ids == [ STATION_NODE_IDS[ first_leg.to_station ] ]
   assert offboarding_anchor.start_time == first_leg.end_time


def Test_Build_TestAttractionModeTransportation_ExpectBoardingPin(
      stub_walk_route_anchor_dependencies: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   transportation = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True,
      start_time=ATTRACTION_MODE_START_TIME,
      end_time=ATTRACTION_MODE_END_TIME,
      legs=ZOOMOBILE_LEGS )
   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda name, legs=None, endpoint=None: ONBOARD_NODE_ID )
   itinerary = _itinerary( transportations=[ transportation ] )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   boarding_anchor = anchors[ Position.SECOND ]
   assert [ anchor.schedule_item_kind for anchor in anchors ] == [
      ScheduleItemKind.ENTRANCE,
      ScheduleItemKind.TRANSPORTATION,
   ]
   assert boarding_anchor.schedule_item_kind == ScheduleItemKind.TRANSPORTATION
   assert boarding_anchor.item_key == transportation.name
   assert boarding_anchor.walk_node_ids == [ ONBOARD_NODE_ID ]
   assert boarding_anchor.start_time == transportation.start_time


def Test_AttractionModeTransportationAnchor_TestMissingStartTime_ExpectNone() -> None:
   transportation = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True,
      start_time=None,
      end_time=ATTRACTION_MODE_END_TIME,
      legs=ZOOMOBILE_LEGS )

   anchor = WalkRouteAnchorBuilder._attraction_mode_transportation_anchor(
      transportation )

   assert anchor is None


def Test_AttractionModeTransportationAnchor_TestMissingEndTime_ExpectNone() -> None:
   transportation = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True,
      start_time=ATTRACTION_MODE_START_TIME,
      end_time=None,
      legs=ZOOMOBILE_LEGS )

   anchor = WalkRouteAnchorBuilder._attraction_mode_transportation_anchor(
      transportation )

   assert anchor is None


def Test_AttractionModeTransportationAnchor_TestMissingWalkNode_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   transportation = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True,
      start_time=ATTRACTION_MODE_START_TIME,
      end_time=ATTRACTION_MODE_END_TIME,
      legs=ZOOMOBILE_LEGS )
   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda name, legs=None, endpoint=None: None )

   anchor = WalkRouteAnchorBuilder._attraction_mode_transportation_anchor(
      transportation )

   assert anchor is None


def Test_Build_TestAttractionModeWithoutResolvedNode_ExpectEmpty(
      stub_walk_route_anchor_dependencies: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   transportation = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=True,
      start_time=ATTRACTION_MODE_START_TIME,
      end_time=ATTRACTION_MODE_END_TIME,
      legs=ZOOMOBILE_LEGS )
   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda name, legs=None, endpoint=None: None )
   itinerary = _itinerary( transportations=[ transportation ] )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   assert anchors == []


def Test_Build_TestEntranceOnlyContentStops_ExpectEmpty(
      stub_walk_route_anchor_dependencies: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   entrance = ItineraryStop(
      schedule_item_kind=ScheduleItemKind.ENTRANCE,
      item_key=ENTRANCE_ITEM_KEY,
      walk_node_ids=[ ENTRANCE_NODE_ID ],
      start_time=ARRIVAL_TIME,
      end_time=ARRIVAL_TIME )
   monkeypatch.setattr(
      ItineraryStopWalkRouteSorter,
      'sort',
      lambda stops: [ entrance ] )
   itinerary = _itinerary( animals=[ SCHEDULED_LION ] )

   anchors = WalkRouteAnchorBuilder.build( itinerary )

   assert anchors == []
