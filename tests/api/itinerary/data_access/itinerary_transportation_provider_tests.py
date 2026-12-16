from __future__ import annotations

from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_transportation_provider import ItineraryTransportationProvider
from api.itinerary.data_access.itinerary_transportation_route_marker_provider import ItineraryTransportationRouteMarkerProvider
from api.models.itinerary_transportation_leg import ItineraryTransportationLeg
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )

MAIN = TestPlaces.transportation.MAIN_ZOOMOBILE_STATION
CANADA = TestPlaces.transportation.CANADIAN_DOMAIN_ZOOMOBILE_STATION
TRANSPORTATION_PROVIDER_SCHEMA = """
CREATE TABLE ItineraryTransportation (
   TRANSPORTATION           TEXT        NOT NULL,
   OLD_LIKELIHOOD           INTEGER,
   NEW_LIKELIHOOD           INTEGER,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   START_TIME               TEXT,
   END_TIME                 TEXT,
   ROUTE                    TEXT,
   BULK_TRANSIT_EVALUATED   INTEGER     NOT NULL DEFAULT 0,
   PRIMARY KEY ( TRANSPORTATION, ADDED_AS_ATTRACTION )
);

CREATE TABLE ItineraryTransportationLeg (
   TRANSPORTATION           TEXT        NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   FROM_STATION             TEXT        NOT NULL,
   TO_STATION               TEXT        NOT NULL,
   START_TIME               TEXT        NOT NULL,
   END_TIME                 TEXT        NOT NULL
);

CREATE TABLE ItineraryTransportationRouteMarker (
   TRANSPORTATION           TEXT        NOT NULL,
   ADDED_AS_ATTRACTION      INTEGER     NOT NULL DEFAULT 0,
   SEQUENCE                 INTEGER     NOT NULL,
   MARKER_ORDER             INTEGER     NOT NULL,
   MARKER_ID                TEXT        NOT NULL
);

CREATE TABLE ItineraryAnimal (
   SPECIES                 TEXT        NOT NULL,
   EXHIBIT                 TEXT        NOT NULL,
   ENCLOSURE_NAME          TEXT,
   OLD_LIKELIHOOD          INTEGER,
   NEW_LIKELIHOOD          INTEGER,
   IS_ADDED                INTEGER     NOT NULL DEFAULT 0,
   COVERED_BY_TALK         INTEGER     NOT NULL DEFAULT 0,
   ADDED_BY_TRANSPORTATION INTEGER     NOT NULL DEFAULT 0,
   START_TIME              TEXT,
   END_TIME                TEXT
);

CREATE TABLE TransportationAnimal (
   TRANSPORTATION      TEXT        NOT NULL,
   FROM_STATION        TEXT        NOT NULL,
   TO_STATION          TEXT        NOT NULL,
   SPECIES             TEXT        NOT NULL,
   EXHIBIT             TEXT        NOT NULL,
   ENCLOSURE_NAME      TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT, ENCLOSURE_NAME )
);
"""


@pytest.fixture
def transportation_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( TRANSPORTATION_PROVIDER_SCHEMA )
   conn.commit()

   yield conn

   conn.close()


def Test_InsertItineraryTransportation_TestNewRow_ExpectInserted(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   start_time = TIME_10_00_AM
   duration_minutes = 75
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   route = 'summer'
   new_likelihood = 100
   cur = transportation_provider_conn.cursor()

   inserted = ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=new_likelihood,
      added_as_attraction=added_as_attraction,
      start_time=start_time,
      end_time=end_time,
      route=route )
   transportation_provider_conn.commit()
   cur.close()
   row = transportation_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, ROUTE, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( transportation, ),
   ).fetchone()

   assert inserted is True
   assert row is not None
   assert row[ 'START_TIME' ] == start_time
   assert row[ 'END_TIME' ] == end_time
   assert row[ 'ROUTE' ] == route
   assert row[ 'BULK_TRANSIT_EVALUATED' ] == 0


def Test_InsertItineraryTransportation_TestDuplicateRow_ExpectIgnored(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   first_likelihood = 100
   duplicate_likelihood = 50
   cur = transportation_provider_conn.cursor()
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=first_likelihood,
      added_as_attraction=added_as_attraction )

   duplicate_inserted = ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=duplicate_likelihood,
      added_as_attraction=added_as_attraction )
   transportation_provider_conn.commit()
   cur.close()
   row = transportation_provider_conn.execute(
      """   SELECT NEW_LIKELIHOOD
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( transportation, ),
   ).fetchone()

   assert duplicate_inserted is False
   assert row is not None
   assert row[ 'NEW_LIKELIHOOD' ] == first_likelihood


def Test_InsertItineraryTransportationLegs_TestLegs_ExpectPersistedRows(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   start_time = TIME_10_00_AM
   duration_minutes = 20
   end_time = DateValues.add_minutes_to_time( start_time, duration_minutes )
   legs = [
      ItineraryTransportationLeg(
         transportation=transportation,
         from_station=MAIN,
         to_station=CANADA,
         start_time=start_time,
         end_time=end_time,
         added_as_attraction=added_as_attraction ),
   ]
   cur = transportation_provider_conn.cursor()

   ItineraryTransportationProvider.insert_itinerary_transportation_legs(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction,
      legs=legs )
   transportation_provider_conn.commit()
   cur.close()
   persisted_legs = transportation_provider_conn.execute(
      """   SELECT FROM_STATION, TO_STATION, START_TIME, END_TIME
            FROM ItineraryTransportationLeg
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( transportation, ),
   ).fetchall()

   assert len( persisted_legs ) == len( legs )
   assert persisted_legs[ Position.FIRST ][ 'FROM_STATION' ] == MAIN
   assert persisted_legs[ Position.FIRST ][ 'TO_STATION' ] == CANADA


def Test_ClearItineraryTransportationScheduleTimes_TestScheduledRow_ExpectClearedFields(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   start_time = TIME_10_00_AM
   duration_minutes = 75
   cur = transportation_provider_conn.cursor()
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=100,
      added_as_attraction=added_as_attraction,
      start_time=start_time,
      end_time=DateValues.add_minutes_to_time( start_time, duration_minutes ),
      route='summer',
      bulk_transit_evaluated=True )

   ItineraryTransportationProvider.clear_itinerary_transportation_schedule_times(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction )
   transportation_provider_conn.commit()
   cur.close()
   row = transportation_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, ROUTE, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( transportation, ),
   ).fetchone()

   assert row is not None
   assert row[ 'START_TIME' ] is None
   assert row[ 'END_TIME' ] is None
   assert row[ 'ROUTE' ] is None
   assert row[ 'BULK_TRANSIT_EVALUATED' ] == 0


def Test_SetItineraryTransportationBulkTransitEvaluated_TestRow_ExpectUpdatedFlag(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   bulk_transit_evaluated = True
   cur = transportation_provider_conn.cursor()
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=100,
      added_as_attraction=added_as_attraction )

   ItineraryTransportationProvider.set_itinerary_transportation_bulk_transit_evaluated(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction,
      bulk_transit_evaluated=bulk_transit_evaluated )
   transportation_provider_conn.commit()
   cur.close()
   row = transportation_provider_conn.execute(
      """   SELECT BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            WHERE TRANSPORTATION = ?
              AND ADDED_AS_ATTRACTION = 1;
      """,
      ( transportation, ),
   ).fetchone()

   assert row is not None
   assert row[ 'BULK_TRANSIT_EVALUATED' ] == int( bulk_transit_evaluated )


def Test_DeleteItineraryTransportation_TestScheduledRow_ExpectRowLegsAndMarkersRemoved(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   added_as_attraction = True
   start_time = TIME_10_00_AM
   duration_minutes = 20
   cur = transportation_provider_conn.cursor()
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=100,
      added_as_attraction=added_as_attraction )
   ItineraryTransportationProvider.insert_itinerary_transportation_legs(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction,
      legs=[
         ItineraryTransportationLeg(
            transportation=transportation,
            from_station=MAIN,
            to_station=CANADA,
            start_time=start_time,
            end_time=DateValues.add_minutes_to_time(
               start_time,
               duration_minutes ),
            added_as_attraction=added_as_attraction ),
      ] )
   ItineraryTransportationRouteMarkerProvider.insert_itinerary_transportation_route_markers(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction,
      route_marker_sequences=[ [ 'm-a', 'm-b' ] ] )

   ItineraryTransportationProvider.delete_itinerary_transportation(
      cur,
      transportation=transportation,
      added_as_attraction=added_as_attraction )
   transportation_provider_conn.commit()
   cur.close()
   transportation_count = transportation_provider_conn.execute(
      'SELECT COUNT(*) FROM ItineraryTransportation;' ).fetchone()[ Position.FIRST ]
   leg_count = transportation_provider_conn.execute(
      'SELECT COUNT(*) FROM ItineraryTransportationLeg;' ).fetchone()[ Position.FIRST ]
   marker_count = transportation_provider_conn.execute(
      'SELECT COUNT(*) FROM ItineraryTransportationRouteMarker;' ).fetchone()[
      Position.FIRST ]

   assert transportation_count == 0
   assert leg_count == 0
   assert marker_count == 0


def Test_ClearAllItineraryTransportationScheduleTimes_TestScheduledRows_ExpectAllCleared(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation = TransportationName.ZOOMOBILE
   attraction_start_time = TIME_10_00_AM
   attraction_duration_minutes = 75
   transit_start_time = DateValues.display_time_string( time( 11, 30 ) )
   transit_duration_minutes = 30
   cur = transportation_provider_conn.cursor()
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=100,
      added_as_attraction=True,
      start_time=attraction_start_time,
      end_time=DateValues.add_minutes_to_time(
         attraction_start_time,
         attraction_duration_minutes ),
      route='summer' )
   ItineraryTransportationProvider.insert_itinerary_transportation(
      cur,
      transportation=transportation,
      old_likelihood=None,
      new_likelihood=100,
      added_as_attraction=False,
      start_time=transit_start_time,
      end_time=DateValues.add_minutes_to_time(
         transit_start_time,
         transit_duration_minutes ),
      route='transit' )

   ItineraryTransportationProvider.clear_all_itinerary_transportation_schedule_times(
      cur )
   transportation_provider_conn.commit()
   cur.close()
   rows = transportation_provider_conn.execute(
      """   SELECT START_TIME, END_TIME, ROUTE, BULK_TRANSIT_EVALUATED
            FROM ItineraryTransportation
            ORDER BY ADDED_AS_ATTRACTION;
      """,
   ).fetchall()

   assert len( rows ) == 2
   assert all( row[ 'START_TIME' ] is None for row in rows )
   assert all( row[ 'END_TIME' ] is None for row in rows )
   assert all( row[ 'ROUTE' ] is None for row in rows )
   assert all( row[ 'BULK_TRANSIT_EVALUATED' ] == 0 for row in rows )
