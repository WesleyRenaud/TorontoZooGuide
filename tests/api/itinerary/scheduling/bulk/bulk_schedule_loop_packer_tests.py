from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.domain.itinerary_builder import ItineraryBuilder
from api.itinerary.routing.itinerary_schedule_window import ItineraryScheduleWindow
from api.itinerary.scheduling.bulk.attraction_animal_coverer import AttractionAnimalCoverer
from api.itinerary.scheduling.bulk.bulk_schedule_loop_packer import BulkScheduleLoopPacker
from api.itinerary.scheduling.bulk.bulk_schedule_start_state import BulkScheduleStartState
from api.itinerary.scheduling.bulk.bulk_schedule_window_prep import BulkScheduleWindowPrep
from api.itinerary.scheduling.bulk.guardians_talk_animal_coverer import GuardiansTalkAnimalCoverer
from api.itinerary.scheduling.bulk.loop_schedule_unit import LoopScheduleUnit
from api.shared.calendar_dates import DateValues
from api.shared.enums.position import Position
from api.shared.operating_hours import OperatingHours
from api.walk_graph.domain.walk_graph import WalkGraph

TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

SPLASH_ISLAND = TestPlaces.attractions.SPLASH_ISLAND
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU
ENTRANCE_NODE_ID = 'n-entrance'
SPLASH_NODE_ID = 'n-splash'

KANGAROO = ItineraryAnimalRecord(
   species=TestPlaces.animals.WESTERN_GREY_KANGAROO,
   exhibit=TestPlaces.exhibits.AUSTRALASIA_OUTDOOR,
   old_likelihood=None,
   new_likelihood=100,
)
TIGER = ItineraryAnimalRecord(
   species=TestPlaces.animals.AMUR_TIGER,
   exhibit=TestPlaces.exhibits.EURASIA_WILDS,
   old_likelihood=None,
   new_likelihood=100,
)
WALK_THRU = ItineraryAttractionRecord(
   attraction=KANGAROO_WALK_THRU,
   old_likelihood=None,
   new_likelihood=100,
)
SPLASH = ItineraryAttractionRecord(
   attraction=SPLASH_ISLAND,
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
         'id': SPLASH_NODE_ID,
         'x': 0.1,
         'y': 0.0,
         'x_px': 10.0,
         'y_px': 0.0,
      },
   ],
   'edges': [
      {
         'from': ENTRANCE_NODE_ID,
         'to': SPLASH_NODE_ID,
         'length_px': 10.0,
      },
   ],
}

WINDOW_PREP = BulkScheduleWindowPrep(
   saved_itinerary=SavedItinerary(
      date_value=DateValues.date_key_string( date( 2026, 6, 20 ) ),
      arrival_time=TIME_9_30_AM,
      departure_time=TIME_5_00_PM,
   ),
   previous_itinerary=ItineraryBuilder.empty(),
   itinerary_context={},
   anchor_seconds=DateValues.time_value_in_seconds( TIME_9_30_AM ),
   day_end_seconds=DateValues.time_value_in_seconds( TIME_5_00_PM ),
   blockers=[],
   walk_graph=TEST_GRAPH,
   start_state=BulkScheduleStartState(
      start_node_id=ENTRANCE_NODE_ID,
      schedule_anchor_seconds=DateValues.time_value_in_seconds( TIME_9_30_AM ) ),
   schedule_windows=[
      ItineraryScheduleWindow(
         start_seconds=DateValues.time_value_in_seconds( TIME_9_30_AM ),
         end_seconds=DateValues.time_value_in_seconds( TIME_5_00_PM ) ),
   ],
   loop_pins=[],
   visit_date=None,
   zoo_operating_hours=None,
)


@pytest.fixture
def packer_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_PackStops_TestAttractionOnly_ExpectAttractionLoopUnit(
      packer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   splash_unit = LoopScheduleUnit(
      loop_id='splash',
      stops=[ SPLASH ],
      entry_walk_node_id=SPLASH_NODE_ID,
      exit_walk_node_id=SPLASH_NODE_ID,
      side_cluster_id=None,
      loop_index_in_side_cluster=None,
      traversal=None )
   captured_loop_units: list[ list[ LoopScheduleUnit ] ] = []

   monkeypatch.setattr(
      GuardiansTalkAnimalCoverer,
      'keys_to_cover',
      lambda conn, loop_pins, animals: {} )
   monkeypatch.setattr(
      AttractionAnimalCoverer,
      'keys_to_cover',
      lambda conn, attraction_names, animals: {} )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.MasterRouteLoopStopGrouper.group',
      lambda stops: [ [ SPLASH ] ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.LoopScheduleUnitBuilder.build',
      lambda loop_groups: [ splash_unit ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.BulkScheduleLoopPinAttacher.attach_to_windows',
      lambda schedule_windows, loop_pins: schedule_windows )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.MasterRouteLoopScheduler.schedule',
      lambda conn, loop_units, **kwargs: (
         captured_loop_units.append( loop_units ),
         [],
         kwargs[ 'schedule_cursor_seconds' ],
      )[ 1: ] )

   packing = BulkScheduleLoopPacker.pack_stops(
      packer_conn,
      prep=WINDOW_PREP,
      stops_to_schedule=[ SPLASH ] )

   assert packing.covered_by_talk == {}
   assert packing.covered_by_attraction == {}
   assert len( packing.loop_units ) == 1
   assert packing.loop_units[ Position.FIRST ].stops == [ SPLASH ]
   assert packing.remaining_stops == []
   assert captured_loop_units == [ [ splash_unit ] ]


def Test_PackStops_TestWalkThruAndAnimals_ExpectKangarooExcludedFromPackList(
      packer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   covered = {
      KANGAROO.viewing_spot_key(): ( KANGAROO, KANGAROO_WALK_THRU ),
   }
   grouped_stops: list[ list[ object ] ] = []

   monkeypatch.setattr(
      GuardiansTalkAnimalCoverer,
      'keys_to_cover',
      lambda conn, loop_pins, animals: {} )
   monkeypatch.setattr(
      AttractionAnimalCoverer,
      'keys_to_cover',
      lambda conn, attraction_names, animals: covered )
   monkeypatch.setattr(
      AttractionAnimalCoverer,
      'merge_keys',
      lambda covered_by_talk, covered_by_attraction: covered_by_attraction )
   monkeypatch.setattr(
      GuardiansTalkAnimalCoverer,
      'excluding_covered',
      lambda animals, covered_keys: [
         animal
         for animal in animals
         if animal.viewing_spot_key() not in covered_keys
      ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.MasterRouteLoopStopGrouper.group',
      lambda stops: grouped_stops.append( stops ) or [ stops ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.LoopScheduleUnitBuilder.build',
      lambda loop_groups: [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.BulkScheduleLoopPinAttacher.attach_to_windows',
      lambda schedule_windows, loop_pins: schedule_windows )

   packing = BulkScheduleLoopPacker.pack_stops(
      packer_conn,
      prep=WINDOW_PREP,
      stops_to_schedule=[ KANGAROO, TIGER, WALK_THRU ] )

   assert packing.covered_by_attraction == covered
   assert grouped_stops == [ [ TIGER, WALK_THRU ] ]


def Test_PackStops_TestZooOperatingHours_ExpectSoftPinsAttached(
      packer_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   zoo_hours = OperatingHours.from_schedule_times( DateValues.display_time_string( time( 10, 0 ) ), DateValues.display_time_string( time( 16, 0 ) ) )
   assert zoo_hours is not None
   prep = BulkScheduleWindowPrep(
      saved_itinerary=WINDOW_PREP.saved_itinerary,
      previous_itinerary=WINDOW_PREP.previous_itinerary,
      itinerary_context=WINDOW_PREP.itinerary_context,
      anchor_seconds=WINDOW_PREP.anchor_seconds,
      day_end_seconds=WINDOW_PREP.day_end_seconds,
      blockers=WINDOW_PREP.blockers,
      walk_graph=WINDOW_PREP.walk_graph,
      start_state=WINDOW_PREP.start_state,
      schedule_windows=list( WINDOW_PREP.schedule_windows ),
      loop_pins=WINDOW_PREP.loop_pins,
      visit_date=date( 2026, 6, 20 ),
      zoo_operating_hours=zoo_hours,
   )
   captured_soft_pins: list[ object ] = []

   monkeypatch.setattr(
      GuardiansTalkAnimalCoverer,
      'keys_to_cover',
      lambda conn, loop_pins, animals: {} )
   monkeypatch.setattr(
      AttractionAnimalCoverer,
      'keys_to_cover',
      lambda conn, attraction_names, animals: {} )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.MasterRouteLoopStopGrouper.group',
      lambda stops: [ [ SPLASH ] ] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.LoopScheduleUnitBuilder.build',
      lambda loop_groups: [] )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.BulkScheduleLoopPinAttacher.attach_to_windows',
      lambda schedule_windows, loop_pins: schedule_windows )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.AttractionHoursSoftPinResolver.resolve',
      lambda conn, *, attractions, loop_units, visit_date, zoo_operating_hours: (
         captured_soft_pins.append( 'resolved' ) or [] ) )
   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_loop_packer.AttractionHoursSoftPinResolver.attach_to_windows',
      lambda schedule_windows, soft_pins: schedule_windows )

   BulkScheduleLoopPacker.pack_stops(
      packer_conn,
      prep=prep,
      stops_to_schedule=[ SPLASH ] )

   assert captured_soft_pins == [ 'resolved' ]
