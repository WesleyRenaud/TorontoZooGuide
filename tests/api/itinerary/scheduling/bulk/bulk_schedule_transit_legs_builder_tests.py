from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.data_access.saved_itinerary import SavedItinerary
from api.itinerary.routing.itinerary_schedule_window import ItineraryScheduleWindow
from api.itinerary.scheduling.bulk.bulk_schedule_start_state import BulkScheduleStartState
from api.itinerary.scheduling.bulk.bulk_schedule_transit_legs_builder import BulkScheduleTransitLegsBuilder
from api.itinerary.scheduling.bulk.bulk_schedule_window_prep import BulkScheduleWindowPrep
from api.itinerary.scheduling.bulk.transportation_transit_ride_applier import TransportationTransitRideApplier
from api.shared.calendar_dates import DateValues
from api.shared.enums.position import Position
from api.walk_graph.domain.walk_graph import WalkGraph

DATE_2026_07_11 = DateValues.date_key_string( date( 2026, 7, 11 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )

EMPTY_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': 'n-entrance',
   'nodes': [
      {
         'id': 'n-entrance',
         'x': 0.0,
         'y': 0.0,
         'x_px': 0.0,
         'y_px': 0.0,
      },
   ],
   'edges': [],
}

WINDOW_PREP = BulkScheduleWindowPrep(
   saved_itinerary=SavedItinerary(
      date_value=DATE_2026_07_11,
      arrival_time=TIME_9_00_AM,
      departure_time=TIME_6_00_PM,
      transportation_rows=[
         ItineraryTransportationRecord(
            transportation=TestPlaces.transportation.ZOOMMOBILE,
            old_likelihood=None,
            new_likelihood=100,
            added_as_attraction=False ),
      ],
      animal_rows=[
         ItineraryAnimalRecord(
            species='Wood Bison',
            exhibit=TestPlaces.exhibits.CANADIAN_DOMAIN,
            old_likelihood=None,
            new_likelihood=100,
            start_time=DateValues.display_time_string( time( 11, 0 ) ),
            end_time=DateValues.display_time_string( time( 11, 8 ) ),
         ),
      ],
   ),
   previous_itinerary=None,
   itinerary_context={},
   anchor_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
   day_end_seconds=DateValues.time_value_in_seconds( TIME_6_00_PM ),
   blockers=[],
   walk_graph=EMPTY_GRAPH,
   start_state=BulkScheduleStartState(
      start_node_id='n-entrance',
      schedule_anchor_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ) ),
   schedule_windows=[
      ItineraryScheduleWindow(
         start_seconds=DateValues.time_value_in_seconds( TIME_9_00_AM ),
         end_seconds=DateValues.time_value_in_seconds( TIME_6_00_PM ) ),
   ],
   loop_pins=[],
   visit_date=DATE_2026_07_11,
   zoo_operating_hours=None,
)


@pytest.fixture
def builder_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   yield conn
   conn.close()


def Test_Apply_TestTransitZoomobile_ExpectRideApplierCalled(
      builder_conn: sqlite3.Connection,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   captured: dict[ str, object ] = {}

   monkeypatch.setattr(
      'api.itinerary.scheduling.bulk.bulk_schedule_transit_legs_builder.ItineraryProvider.fetch_saved_itinerary',
      lambda conn: WINDOW_PREP.saved_itinerary )
   monkeypatch.setattr(
      TransportationTransitRideApplier,
      'apply',
      lambda conn, **kwargs: captured.update( kwargs ) )

   BulkScheduleTransitLegsBuilder.apply(
      builder_conn,
      prep=WINDOW_PREP )

   assert captured[ 'visit_date' ] == DATE_2026_07_11
   assert captured[ 'schedule_anchor_seconds' ] == DateValues.time_value_in_seconds( TIME_9_00_AM )
   assert len( captured[ 'transit_rows' ] ) == 1
   assert captured[ 'transit_rows' ][ Position.FIRST ].added_as_attraction is False
   assert len( captured[ 'scheduled_animals' ] ) == 1
