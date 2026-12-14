from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3
from typing import NamedTuple

import pytest

from api.itinerary.data_access.itinerary_time_provider import ItineraryTimeProvider
from api.shared.date_values import DateValues


class ItineraryTimes( NamedTuple ):
   arrival_time: str | None
   departure_time: str | None


TIME_PROVIDER_SCHEMA = """
CREATE TABLE ItineraryDate (
   ITINERARY_DATE       TEXT,
   ARRIVAL_TIME         TEXT,
   DEPARTURE_TIME       TEXT
);
"""

ITINERARY_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
SEEDED_ARRIVAL_TIME = DateValues.display_time_string( time( 9, 30 ) )
SEEDED_DEPARTURE_TIME = DateValues.display_time_string( time( 17, 0 ) )


@pytest.fixture
def time_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( TIME_PROVIDER_SCHEMA )
   conn.execute(
      """   INSERT INTO ItineraryDate (
               ITINERARY_DATE,
               ARRIVAL_TIME,
               DEPARTURE_TIME
            )
            VALUES ( ?, ?, ? );
      """,
      ( ITINERARY_DATE, SEEDED_ARRIVAL_TIME, SEEDED_DEPARTURE_TIME ) )
   conn.commit()

   yield conn

   conn.close()


def _fetch_times( conn: sqlite3.Connection ) -> ItineraryTimes:
   row = conn.execute(
      """   SELECT ARRIVAL_TIME, DEPARTURE_TIME
            FROM ItineraryDate
            LIMIT 1;
      """
   ).fetchone()

   assert row is not None
   return ItineraryTimes( row[ 'ARRIVAL_TIME' ], row[ 'DEPARTURE_TIME' ] )


def Test_SetItineraryArrivalTime_TestNewTime_ExpectUpdatedArrivalOnly(
      time_provider_conn: sqlite3.Connection ) -> None:
   arrival_time = DateValues.display_time_string( time( 10, 15 ) )

   updated = ItineraryTimeProvider.set_itinerary_arrival_time(
      time_provider_conn,
      arrival_time )
   persisted_arrival_time, persisted_departure_time = _fetch_times(
      time_provider_conn )

   assert updated
   assert persisted_arrival_time == arrival_time
   assert persisted_departure_time == SEEDED_DEPARTURE_TIME


def Test_SetItineraryDepartureTime_TestNewTime_ExpectUpdatedDepartureOnly(
      time_provider_conn: sqlite3.Connection ) -> None:
   departure_time = DateValues.display_time_string( time( 16, 15 ) )

   updated = ItineraryTimeProvider.set_itinerary_departure_time(
      time_provider_conn,
      departure_time )
   persisted_arrival_time, persisted_departure_time = _fetch_times(
      time_provider_conn )

   assert updated
   assert persisted_arrival_time == SEEDED_ARRIVAL_TIME
   assert persisted_departure_time == departure_time


def Test_SetItineraryArrivalTime_TestNull_ExpectClearedArrivalOnly(
      time_provider_conn: sqlite3.Connection ) -> None:
   arrival_time = None

   updated = ItineraryTimeProvider.set_itinerary_arrival_time(
      time_provider_conn,
      arrival_time )
   persisted_arrival_time, persisted_departure_time = _fetch_times(
      time_provider_conn )

   assert updated
   assert persisted_arrival_time is None
   assert persisted_departure_time == SEEDED_DEPARTURE_TIME
