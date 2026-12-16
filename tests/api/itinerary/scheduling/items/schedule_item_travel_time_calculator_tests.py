from __future__ import annotations

from datetime import date
from datetime import time

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.transit_ride_endpoint import TransitRideEndpoint
from api.itinerary.routing.transportation_walk_node_resolver import TransportationWalkNodeResolver
from api.itinerary.routing.walk_travel_time_calculator import WalkTravelTimeCalculator
from api.itinerary.scheduling.items.schedule_item_travel_time_calculator import ScheduleItemTravelTimeCalculator
from api.models import Animal
from api.models import Attraction
from api.models import GuardiansTalk
from api.models import Itinerary
from api.models import ItineraryEvent
from api.models import WildEncounter
from api.models.itinerary_transportation import ItineraryTransportation
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.calendar_dates import DateValues
from api.shared.enums import ItineraryEventType
from api.shared.enums.transportation_name import TransportationName
from api.walk_graph.data_access.walk_graph_provider import WalkGraphProvider
from api.walk_graph.domain.map_location_kind import MapLocationKind
from api.walk_graph.domain.map_location_walk_node import MapLocationWalkNode
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.domain.walk_graph_node import WalkGraphNode
from api.walk_graph.map_location_walk_node_lookup import MapLocationWalkNodeLookup
from api.walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CANADIAN_DOMAIN_ZOOMOBILE_STATION = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
MAIN_ZOOMOBILE_STATION = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_10_08_AM = DateValues.display_time_string( time( 10, 8 ) )
TIME_10_20_AM = DateValues.display_time_string( time( 10, 20 ) )
TIME_10_45_AM = DateValues.display_time_string( time( 10, 45 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_11_15_AM = DateValues.display_time_string( time( 11, 15 ) )
TIME_11_30_AM = DateValues.display_time_string( time( 11, 30 ) )
TIME_12_00_PM = DateValues.display_time_string( time( 12, 0 ) )
TIME_12_30_PM = DateValues.display_time_string( time( 12, 30 ) )
TIME_1_00_PM = DateValues.display_time_string( time( 13, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

ENTRANCE_NODE_ID = 'n-entrance'
LION_NODE_ID = 'n-lion'
CAROUSEL_NODE_ID = 'n-carousel'
CHEETAH_NODE_ID = 'n-cheetah'
TALK_NODE_ID = 'n-talk'
ENCOUNTER_NODE_ID = 'n-encounter'
OFFBOARD_NODE_ID = 'n-offboard'
ONBOARD_NODE_ID = 'n-onboard'
ARRIVAL_SECONDS = DateValues.time_value_in_seconds( TIME_9_30_AM )
LION_END_SECONDS = DateValues.time_value_in_seconds( TIME_10_08_AM )
CAROUSEL_END_SECONDS = DateValues.time_value_in_seconds( TIME_11_15_AM )
TRAVEL_MINUTES = 6
TRAVEL_SECONDS = TRAVEL_MINUTES * 60
EDGE_LENGTH_PX = WalkTravelTimeCalculator.WALK_PX_PER_MINUTE * TRAVEL_MINUTES


CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
ZEBRA_TALK = TestPlaces.animals.GREVYS_ZEBRA
MEETING_SPOT = TestPlaces.encounters.WILD_ENCOUNTER_AFRICA_MEETING_SPOT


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
      _node( LION_NODE_ID, 10.0, 0.0 ),
      _node( CAROUSEL_NODE_ID, 20.0, 0.0 ),
      _node( CHEETAH_NODE_ID, 30.0, 0.0 ),
      _node( TALK_NODE_ID, 40.0, 0.0 ),
      _node( ENCOUNTER_NODE_ID, 50.0, 0.0 ),
      _node( ONBOARD_NODE_ID, 60.0, 0.0 ),
      _node( OFFBOARD_NODE_ID, 70.0, 0.0 ),
   ],
   'edges': [
      {
         'from': ENTRANCE_NODE_ID,
         'to': LION_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': LION_NODE_ID,
         'to': ENTRANCE_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': LION_NODE_ID,
         'to': CAROUSEL_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': CAROUSEL_NODE_ID,
         'to': LION_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': CAROUSEL_NODE_ID,
         'to': CHEETAH_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': CHEETAH_NODE_ID,
         'to': CAROUSEL_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': CHEETAH_NODE_ID,
         'to': TALK_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': TALK_NODE_ID,
         'to': CHEETAH_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': TALK_NODE_ID,
         'to': ENCOUNTER_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': ENCOUNTER_NODE_ID,
         'to': TALK_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': ENCOUNTER_NODE_ID,
         'to': ONBOARD_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': ONBOARD_NODE_ID,
         'to': ENCOUNTER_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': ONBOARD_NODE_ID,
         'to': OFFBOARD_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
      {
         'from': OFFBOARD_NODE_ID,
         'to': ONBOARD_NODE_ID,
         'length_px': EDGE_LENGTH_PX,
      },
   ],
}

def _walk_node(
      kind: MapLocationKind,
      name: str,
      node_id: str ) -> MapLocationWalkNode:
   return MapLocationWalkNode(
      kind=kind,
      name=name,
      location=name,
      x=0.0,
      y=0.0,
      walk_node_id=node_id,
      snap_distance_px=0.0 )

CAROUSEL_WALK_NODE = _walk_node(
   MapLocationKind.ATTRACTION,
   CAROUSEL,
   CAROUSEL_NODE_ID )
TALK_WALK_NODE = _walk_node(
   MapLocationKind.GUARDIANS_TALK,
   ZEBRA_TALK,
   TALK_NODE_ID )
ENCOUNTER_WALK_NODE = _walk_node(
   MapLocationKind.WILD_ENCOUNTER_MEETING_SPOT,
   MEETING_SPOT,
   ENCOUNTER_NODE_ID )


@pytest.fixture
def stub_schedule_item_travel_time_calculator(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   WalkGraphProvider.fetch.cache_clear()
   monkeypatch.setattr( WalkGraphProvider, 'fetch', lambda: TEST_GRAPH )
   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: {
         ( AFRICAN_LION, AFRICA_SAVANNA, None ): LION_NODE_ID,
         ( TestPlaces.animals.CHEETAH, TestPlaces.exhibits.INDO_MALAYA_OUTDOOR, None ): CHEETAH_NODE_ID,
      }.get( ( species, exhibit, enclosure_name ) ) )

   def _for_map_location(
         kind: MapLocationKind,
         name: str,
         *,
         location: str = '',
         enclosure_name: str | None = None ) -> MapLocationWalkNode | None:
      if kind == MapLocationKind.ATTRACTION and name == CAROUSEL:
         return CAROUSEL_WALK_NODE

      if kind == MapLocationKind.GUARDIANS_TALK and name == ZEBRA_TALK:
         return TALK_WALK_NODE

      if (
            kind == MapLocationKind.WILD_ENCOUNTER_MEETING_SPOT
            and name == MEETING_SPOT ):
         return ENCOUNTER_WALK_NODE

      return None

   monkeypatch.setattr(
      MapLocationWalkNodeLookup,
      'for_map_location',
      _for_map_location )

   def _resolve_transport(
         transportation_name: str,
         *,
         legs: list[ ItineraryTransportationLeg ] | None = None,
         endpoint: TransitRideEndpoint = TransitRideEndpoint.ONBOARDING ) -> str | None:
      if transportation_name != TransportationName.ZOOMOBILE:
         return None

      if endpoint == TransitRideEndpoint.OFFBOARDING:
         return OFFBOARD_NODE_ID

      return ONBOARD_NODE_ID

   monkeypatch.setattr( TransportationWalkNodeResolver, 'resolve', _resolve_transport )


def _saved_itinerary() -> SavedItinerary:
   return SavedItinerary(
      date_value=DATE_2026_06_20,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
   )


def _itinerary_with_lion() -> Itinerary:
   return ItineraryBuilder.build(
      date=DATE_2026_06_20,
      selected_exhibits=[],
      animals=[
         Animal(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_08_AM ),
      ],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )


def _empty_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=DATE_2026_06_20,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )


def _event_only_itinerary() -> Itinerary:
   return ItineraryBuilder.build(
      date=DATE_2026_06_20,
      selected_exhibits=[],
      animals=[],
      attractions=[],
      transportations=[],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[
         ItineraryEvent(
            event_type=ItineraryEventType.LUNCH,
            start_time=TIME_12_00_PM,
            end_time=TIME_12_30_PM ),
      ],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )


def Test_WalkNodeIdForAnimal_TestKnownAnimal_ExpectResolvedNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_animal(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      enclosure_name=None )

   assert result == LION_NODE_ID


def Test_WalkNodeIdForAttraction_TestKnownAttraction_ExpectResolvedNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_attraction(
      CAROUSEL )

   assert result == CAROUSEL_NODE_ID


def Test_WalkNodeIdForAttraction_TestUnknownAttraction_ExpectNone(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_attraction(
      'Unknown Ride' )

   assert result is None


def Test_WalkNodeIdForGuardiansTalk_TestKnownTalk_ExpectResolvedNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_guardians_talk(
      ZEBRA_TALK,
      location=AFRICA_SAVANNA,
      enclosure_name=None )

   assert result == TALK_NODE_ID


def Test_WalkNodeIdForGuardiansTalk_TestUnknownTalk_ExpectNone(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_guardians_talk(
      'Unknown Talk',
      enclosure_name=None )

   assert result is None


def Test_WalkNodeIdForWildEncounter_TestKnownMeetingSpot_ExpectResolvedNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_wild_encounter(
      MEETING_SPOT )

   assert result == ENCOUNTER_NODE_ID


def Test_WalkNodeIdForWildEncounter_TestUnknownMeetingSpot_ExpectNone(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_wild_encounter(
      'Unknown Spot' )

   assert result is None


def Test_EntranceTravelSecondsToWalkNode_TestNone_ExpectZero(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_walk_node(
      None )

   assert result == 0


def Test_EntranceTravelSecondsFromWalkNode_TestNone_ExpectZero(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_walk_node(
      None )

   assert result == 0


def Test_EntranceTravelSecondsToEarliestItem_TestScheduledLion_ExpectTravelFromEntrance(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item(
      _itinerary_with_lion() )

   assert result == TRAVEL_SECONDS


def Test_EntranceTravelSecondsToEarliestItem_TestEmptyItinerary_ExpectZero(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_to_earliest_item(
      _empty_itinerary() )

   assert result == 0


def Test_EntranceTravelSecondsFromLatestItem_TestScheduledLion_ExpectTravelToEntrance(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item(
      _itinerary_with_lion() )

   assert result == TRAVEL_SECONDS


def Test_EntranceTravelSecondsFromLatestItem_TestEmptyItinerary_ExpectZero(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item(
      _empty_itinerary() )

   assert result == 0


def Test_EntranceTravelSecondsFromLatestItem_TestGuardiansTalk_ExpectTravelToEntrance(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   itinerary = _empty_itinerary()
   itinerary.guardians_talks = [
      GuardiansTalk(
         name=ZEBRA_TALK,
         location=AFRICA_SAVANNA,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_12_00_PM,
         end_time=TIME_12_30_PM ),
   ]

   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_latest_scheduled_item(
      itinerary )

   assert result == TALK_NODE_ID
   # Talk is four edges from entrance in TEST_GRAPH.
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item(
      itinerary )

   assert result == TRAVEL_SECONDS * 4


def Test_EntranceTravelSecondsFromLatestItem_TestSeedAfricanPenguinTalk_ExpectNonZeroTravel(
      ) -> None:
   MapLocationWalkNodeLookup.by_key.cache_clear()
   WalkGraphProvider.fetch.cache_clear()

   itinerary = _empty_itinerary()
   itinerary.guardians_talks = [
      GuardiansTalk(
         name=TestPlaces.animals.AFRICAN_PENGUIN,
         location=AFRICA_SAVANNA,
         enclosure_name=TestPlaces.enclosures.OUTDOOR,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_12_00_PM,
         end_time=TIME_12_30_PM ),
   ]

   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_latest_scheduled_item(
      itinerary )

   assert result is not None
   result = ScheduleItemTravelTimeCalculator.entrance_travel_seconds_from_latest_item(
      itinerary )

   assert result > 0


def Test_WalkNodeIdForLatestScheduledItem_TestTransportationOffboard_ExpectOffboardNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   itinerary = _empty_itinerary()
   itinerary.animals = [
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM ),
   ]
   itinerary.transportations = [
      ItineraryTransportation(
         name=TransportationName.ZOOMOBILE,
         added_as_attraction=False,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_30_AM,
         legs=[
            ItineraryTransportationLeg(
               from_station='Africa',
               to_station='Americas',
               start_time=TIME_11_00_AM,
               end_time=TIME_11_30_AM,
               transportation=TransportationName.ZOOMOBILE,
               added_as_attraction=False ),
         ] ),
   ]

   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_latest_scheduled_item(
      itinerary )

   assert result == OFFBOARD_NODE_ID


def Test_WalkNodeIdForEarliestScheduledItem_TestCoveredByTalkExcluded_ExpectAttractionNode(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   itinerary = _empty_itinerary()
   itinerary.animals = [
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM,
         covered_by_talk=True ),
   ]
   itinerary.attractions = [
      Attraction(
         name=CAROUSEL,
         free_with_admission=True,
         start_time=DateValues.display_time_string( time( 10, 30 ) ),
         end_time=TIME_10_45_AM ),
   ]

   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_earliest_scheduled_item(
      itinerary )

   assert result == CAROUSEL_NODE_ID


def Test_ScheduledStopsWithWalkNodes_TestTalkAndEncounter_ExpectWalkNodes(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   itinerary = _empty_itinerary()
   itinerary.guardians_talks = [
      GuardiansTalk(
         name=ZEBRA_TALK,
         location=AFRICA_SAVANNA,
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_12_00_PM,
         end_time=TIME_12_30_PM ),
   ]
   itinerary.wild_encounters = [
      WildEncounter(
         name=TestPlaces.exhibits.AFRICAN_RAINFOREST,
         meeting_spot=MEETING_SPOT,
         link='african-rainforest',
         x_coord=0.0,
         y_coord=0.0,
         start_time=TIME_1_00_PM,
         end_time=DateValues.display_time_string( time( 13, 45 ) ) ),
   ]

   stops = ScheduleItemTravelTimeCalculator._scheduled_stops_with_walk_nodes( itinerary )

   assert [ ( stop.walk_node_id, stop.start_seconds ) for stop in stops ] == [
      ( TALK_NODE_ID, DateValues.time_value_in_seconds( TIME_12_00_PM ) ),
      ( ENCOUNTER_NODE_ID, DateValues.time_value_in_seconds( TIME_1_00_PM ) ),
   ]


def Test_EarliestScheduleStartSecondsWithTravel_TestAfterPreviousAnimal_ExpectEndPlusTravel(
      stub_schedule_item_travel_time_calculator: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   itinerary_context = {
      'animal_coordinator': object(),
      'attraction_coordinator': object(),
      'guardians_coordinator': object(),
      'wild_encounter_coordinator': object(),
      'visit_date_temp': 20.0,
   }

   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: _itinerary_with_lion() )

   earliest_start = ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel(
      _saved_itinerary(),
      candidate_walk_node_id=CAROUSEL_NODE_ID,
      visit_anchor_seconds=ARRIVAL_SECONDS,
      itinerary_context=itinerary_context )

   assert earliest_start == LION_END_SECONDS + TRAVEL_SECONDS


def Test_EarliestScheduleStartSecondsWithTravel_TestMissingWalkNode_ExpectAnchor(
      stub_schedule_item_travel_time_calculator: None ) -> None:
   result = ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel(
      _saved_itinerary(),
      candidate_walk_node_id=None,
      visit_anchor_seconds=ARRIVAL_SECONDS,
      itinerary_context={} )

   assert result == ARRIVAL_SECONDS


def Test_EarliestScheduleStartSecondsWithTravel_TestOpenAnchorAtNineThirty_ExpectTravelOffset(
      stub_schedule_item_travel_time_calculator: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   empty_saved_itinerary = SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 6, 22 ) ),
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
   )
   open_seconds = DateValues.time_value_in_seconds( TIME_9_30_AM )

   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.build(
         date=saved_itinerary.date_value or '',
         selected_exhibits=[],
         animals=[],
         attractions=[],
         transportations=[],
         transportation_stations=[],
         guardians_talks=[],
         wild_encounters=[],
         events=[],
         arrival_time=saved_itinerary.arrival_time,
         departure_time=saved_itinerary.departure_time ) )

   earliest_start = ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel(
      empty_saved_itinerary,
      candidate_walk_node_id=LION_NODE_ID,
      visit_anchor_seconds=open_seconds,
      itinerary_context={} )

   assert earliest_start == open_seconds + TRAVEL_SECONDS
   assert DateValues.schedule_time_key_from_seconds( earliest_start ) == DateValues.schedule_time_key_from_seconds(
      open_seconds + TRAVEL_SECONDS )


def Test_EarliestScheduleStartSecondsWithTravel_TestStartTimeFilter_ExpectEarlierStopOnly(
      stub_schedule_item_travel_time_calculator: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   itinerary = _empty_itinerary()
   itinerary.animals = [
      Animal(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         start_time=TIME_10_00_AM,
         end_time=TIME_10_08_AM ),
   ]
   itinerary.attractions = [
      Attraction(
         name=CAROUSEL,
         free_with_admission=True,
         start_time=TIME_11_00_AM,
         end_time=TIME_11_15_AM ),
   ]

   monkeypatch.setattr(
      ItineraryBuilder,
      'build_current',
      lambda saved_itinerary, **context: itinerary )

   earliest_start = ScheduleItemTravelTimeCalculator.earliest_schedule_start_seconds_with_travel(
      _saved_itinerary(),
      candidate_walk_node_id=CHEETAH_NODE_ID,
      visit_anchor_seconds=ARRIVAL_SECONDS,
      itinerary_context={},
      start_time=TIME_10_45_AM )

   assert earliest_start == LION_END_SECONDS + ( 2 * TRAVEL_SECONDS )
   assert earliest_start != CAROUSEL_END_SECONDS + TRAVEL_SECONDS


def Test_WalkNodeIdForEarliestScheduledItem_TestOnlyEventTimed_ExpectNone() -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_earliest_scheduled_item(
      _event_only_itinerary() )

   assert result is None


def Test_WalkNodeIdForLatestScheduledItem_TestOnlyEventTimed_ExpectNone() -> None:
   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_latest_scheduled_item(
      _event_only_itinerary() )

   assert result is None


def Test_WalkNodeIdForLatestScheduledItem_TestEarlierTransportSkipped_ExpectLaterStop(
      stub_schedule_item_travel_time_calculator: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   earlier = ItineraryTransportation(
      name=TransportationName.ZOOMOBILE,
      added_as_attraction=False,
      start_time=TIME_10_00_AM,
      end_time=TIME_10_20_AM,
      legs=[
         ItineraryTransportationLeg(
            MAIN_ZOOMOBILE_STATION,
            CANADIAN_DOMAIN_ZOOMOBILE_STATION,
            TIME_10_00_AM,
            TIME_10_20_AM,
            TransportationName.ZOOMOBILE,
            False ),
      ] )
   later_attraction = Attraction(
      name=CAROUSEL,
      free_with_admission=0,
      likelihood=100,
      start_time=TIME_11_00_AM,
      end_time=TIME_11_15_AM )

   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda name, legs=None, endpoint=None: (
         OFFBOARD_NODE_ID
         if endpoint == TransitRideEndpoint.OFFBOARDING
         else ONBOARD_NODE_ID ) )
   monkeypatch.setattr(
      MapLocationWalkNodeLookup,
      'for_map_location',
      lambda kind, name, *, location='', enclosure_name=None: (
         MapLocationWalkNode(
            kind=MapLocationKind.ATTRACTION,
            name=CAROUSEL,
            location='',
            x=20.0,
            y=0.0,
            walk_node_id=CAROUSEL_NODE_ID,
            snap_distance_px=0.0 )
         if kind == MapLocationKind.ATTRACTION and name == CAROUSEL
         else None ) )

   itinerary = ItineraryBuilder.build(
      date=DATE_2026_06_20,
      selected_exhibits=[],
      animals=[],
      attractions=[ later_attraction ],
      transportations=[ earlier ],
      transportation_stations=[],
      guardians_talks=[],
      wild_encounters=[],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )

   result = ScheduleItemTravelTimeCalculator.walk_node_id_for_latest_scheduled_item(
      itinerary )

   assert result == CAROUSEL_NODE_ID


def Test_ScheduledStopsWithWalkNodes_TestTransportDeletedTalkEncounterAndMissingNode_ExpectFiltered(
      stub_schedule_item_travel_time_calculator: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda name, legs=None, endpoint=None: ONBOARD_NODE_ID )
   monkeypatch.setattr(
      MapLocationWalkNodeLookup,
      'for_map_location',
      lambda kind, name, *, location='', enclosure_name=None: None )

   itinerary = ItineraryBuilder.build(
      date=DATE_2026_06_20,
      selected_exhibits=[],
      animals=[],
      attractions=[
         Attraction(
            name='Unknown Attraction',
            free_with_admission=0,
            likelihood=100,
            start_time=TIME_11_00_AM,
            end_time=TIME_11_15_AM ),
      ],
      transportations=[
         ItineraryTransportation(
            name=TransportationName.ZOOMOBILE,
            added_as_attraction=False,
            start_time=TIME_10_00_AM,
            end_time=TIME_10_20_AM,
            legs=[
               ItineraryTransportationLeg(
                  MAIN_ZOOMOBILE_STATION,
                  CANADIAN_DOMAIN_ZOOMOBILE_STATION,
                  TIME_10_00_AM,
                  TIME_10_20_AM,
                  TransportationName.ZOOMOBILE,
                  False ),
            ] ),
      ],
      transportation_stations=[],
      guardians_talks=[
         GuardiansTalk(
            name=ZEBRA_TALK,
            location='Africa',
            x_coord=0.0,
            y_coord=0.0,
            start_time=TIME_1_00_PM,
            end_time=DateValues.display_time_string( time( 13, 15 ) ),
            is_deleted=True ),
      ],
      wild_encounters=[
         WildEncounter(
            name='Deleted Encounter',
            meeting_spot=MEETING_SPOT,
            link='',
            start_time=DateValues.display_time_string( time( 14, 0 ) ),
            end_time=DateValues.display_time_string( time( 14, 30 ) ),
            is_deleted=True ),
      ],
      events=[],
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM )

   stops = ScheduleItemTravelTimeCalculator._scheduled_stops_with_walk_nodes( itinerary )

   assert [ stop.walk_node_id for stop in stops ] == [ ONBOARD_NODE_ID ]
