from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_guardians_talk_record import ItineraryGuardiansTalkRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.itinerary_wild_encounter_record import ItineraryWildEncounterRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_schedule_window import ItineraryScheduleWindow
from api.itinerary.scheduling.bulk.bulk_schedule_window_preparer import BulkScheduleWindowPreparer
from api.itinerary.scheduling.items.prepared_schedule_window import PreparedScheduleWindow
from api.shared.calendar_dates import DateValues
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver

AFRICAN_LION = TestPlaces.animals.AFRICAN_LION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
TIME_2_00_PM = DateValues.display_time_string( time( 14, 0 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

EMPTY_SAVED_ITINERARY = SavedItinerary(
   date_value=DATE_2026_06_20,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
)

SAVED_ITINERARY_WITH_TALK = SavedItinerary(
   date_value=DATE_2026_06_15,
   arrival_time=TIME_9_30_AM,
   departure_time=TIME_5_00_PM,
   guardians_talk_rows=[
      ItineraryGuardiansTalkRecord(
         talk_name=TestPlaces.animals.GREVYS_ZEBRA,
         start_time=TIME_2_00_PM,
         end_time=DateValues.display_time_string( time( 14, 30 ) ),
         is_deleted=False,
      ),
   ],
)

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
ENTRANCE_NODE_ID = 'n-entrance'
LION_NODE_ID = 'n-lion'
OPEN_ANCHOR_SECONDS = DateValues.time_value_in_seconds( TIME_9_30_AM )

LION = ItineraryAnimalRecord(
   species=AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
   old_likelihood=None,
   new_likelihood=100,
)
PENGUIN = ItineraryAnimalRecord(
   species=TestPlaces.animals.AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
   old_likelihood=None,
   new_likelihood=100,
)

TEST_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': ENTRANCE_NODE_ID,
   'nodes': [
      {
         'id': ENTRANCE_NODE_ID,
         'x': 0.0,
         'y': 0.0,
         'x_px': 0.0,
         'y_px': 0.0,
      },
      {
         'id': LION_NODE_ID,
         'x': 0.1,
         'y': 0.0,
         'x_px': 10.0,
         'y_px': 0.0,
      },
   ],
   'edges': [
      {
         'from': ENTRANCE_NODE_ID,
         'to': LION_NODE_ID,
         'length_px': 10.0,
      },
   ],
}


def Test_HasItemsToRebuild_TestEmptyGuestItems_ExpectFalse() -> None:
   result = BulkScheduleWindowPreparer.has_items_to_rebuild( EMPTY_SAVED_ITINERARY )

   assert not result


def Test_HasItemsToRebuild_TestGuardiansTalkOnly_ExpectTrue() -> None:
   result = BulkScheduleWindowPreparer.has_items_to_rebuild( SAVED_ITINERARY_WITH_TALK )

   assert result


def Test_HasItemsToRebuild_TestAnimalRow_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      animal_rows=[
         ItineraryAnimalRecord(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            old_likelihood=None,
            new_likelihood=100,
         ),
      ],
   )

   result = BulkScheduleWindowPreparer.has_items_to_rebuild( saved )

   assert result


def Test_HasItemsToRebuild_TestAttractionRow_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      attraction_rows=[
         ItineraryAttractionRecord(
            attraction=CAROUSEL,
            old_likelihood=None,
            new_likelihood=None,
         ),
      ],
   )

   result = BulkScheduleWindowPreparer.has_items_to_rebuild( saved )

   assert result


def Test_HasItemsToRebuild_TestTransportationRow_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=None,
            added_as_attraction=False,
         ),
      ],
   )

   result = BulkScheduleWindowPreparer.has_items_to_rebuild( saved )

   assert result


def Test_HasItemsToRebuild_TestWildEncounterRow_ExpectTrue() -> None:
   saved = SavedItinerary(
      date_value=DATE_2026_06_15,
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
      wild_encounter_rows=[
         ItineraryWildEncounterRecord(
            wild_encounter=TestPlaces.animals.GRIZZLY_BEAR,
            start_time=TIME_2_00_PM,
            end_time=DateValues.display_time_string( time( 14, 45 ) ),
            is_deleted=False,
         ),
      ],
   )

   result = BulkScheduleWindowPreparer.has_items_to_rebuild( saved )

   assert result


def Test_PrepareWindows_TestScheduledGuestItems_ExpectClearAllBeforeRepack(
      monkeypatch: pytest.MonkeyPatch ) -> None:

   prepared_window = PreparedScheduleWindow(
      saved_itinerary=SavedItinerary(
         date_value=DATE_2026_06_20,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
      ),
      window=( DateValues.time_value_in_seconds( TIME_9_30_AM ), DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
      visit_date=date( 2026, 6, 20 ),
   )
   cleared: list[ str ] = []

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryBuilder.build_current',
      lambda saved_itinerary, **context: ItineraryBuilder.empty() )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryScheduleClearer.clear_all',
      lambda conn: cleared.append( 'clear_all' ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: SavedItinerary(
         date_value=DATE_2026_06_20,
         arrival_time=TIME_9_30_AM,
         departure_time=TIME_5_00_PM,
         animal_rows=[
            ItineraryAnimalRecord(
               species=AFRICAN_LION,
               exhibit=AFRICA_SAVANNA,
               old_likelihood=None,
               new_likelihood=100 ),
         ],
         attraction_rows=[
            ItineraryAttractionRecord(
               attraction=CAROUSEL,
               old_likelihood=None,
               new_likelihood=100 ),
         ],
      ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.WalkGraphProvider.fetch',
      lambda: {
         'map_width_px': 100,
         'map_height_px': 100,
         'entrance_node_id': 'n-1',
         'nodes': [],
         'edges': [],
      } )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryStopResolver.resolve_fixed_time',
      lambda itinerary: [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.BulkScheduleLoopPinAttacher.separate_boundaries_and_pins',
      lambda conn, itinerary, fixed_time_stops: ( [], [] ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryScheduleWindowPartitioner.partition',
      lambda schedule_anchor_seconds, day_end_seconds, boundary_stops: [
         ItineraryScheduleWindow(
            start_seconds=schedule_anchor_seconds,
            end_seconds=day_end_seconds ),
      ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.BulkScheduleLoopPinAttacher.keep_completable',
      lambda schedule_windows, loop_pins: loop_pins )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ItineraryProvider.fetch_itinerary_date',
      lambda conn: DATE_2026_06_20 )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_window_preparer.ZooHoursProvider.fetch_zoo_hours_record',
      lambda conn, visit_date: None )

   BulkScheduleWindowPreparer.prepare_windows(
      sqlite3.connect( ':memory:' ),
      prepared_window=prepared_window,
      itinerary_context={} )

   assert cleared == [ 'clear_all' ]


def Test_StartState_TestUnscheduledAnimals_ExpectEntranceAnchor(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: (
         LION_NODE_ID
         if species == AFRICAN_LION and exhibit == AFRICA_SAVANNA
         else None ) )

   start_state = BulkScheduleWindowPreparer.start_state(
      TEST_GRAPH,
      [ LION, PENGUIN ],
      OPEN_ANCHOR_SECONDS )

   assert start_state.start_node_id == ENTRANCE_NODE_ID
   assert start_state.schedule_anchor_seconds == OPEN_ANCHOR_SECONDS


def Test_StartState_TestPreviouslyScheduledAnimal_ExpectResumeAfterLastEnd(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   scheduled_lion = ItineraryAnimalRecord(
      species=AFRICAN_LION,
      exhibit=AFRICA_SAVANNA,
      old_likelihood=None,
      new_likelihood=100,
      start_time=DateValues.display_time_string( time( 9, 0 ) ),
      end_time=DateValues.display_time_string( time( 9, 8 ) ),
   )

   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: (
         LION_NODE_ID
         if species == AFRICAN_LION and exhibit == AFRICA_SAVANNA
         else None ) )

   start_state = BulkScheduleWindowPreparer.start_state(
      TEST_GRAPH,
      [ scheduled_lion, PENGUIN ],
      OPEN_ANCHOR_SECONDS )

   assert start_state.start_node_id == LION_NODE_ID
   assert start_state.schedule_anchor_seconds == OPEN_ANCHOR_SECONDS
