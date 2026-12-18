from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

import pytest

from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName
from api.transportation.data_access.transportation_provider import TransportationProvider

TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
AERIAL_TRAM = 'Aerial Tram'
ZOOMOBILE_RIDE = 'Zoomobile ride'

TRANSPORTATION_PROVIDER_SCHEMA = """
CREATE TABLE Attraction (
   NAME                                  TEXT NOT NULL PRIMARY KEY,
   FREE_WITH_ADMISSION                   INTEGER NOT NULL,
   DESCRIPTION                           TEXT NOT NULL,
   INFO_LINK                             TEXT NOT NULL,
   HYPERLINK_TEXT                        TEXT NOT NULL,
   X_COORD                               REAL NOT NULL,
   Y_COORD                               REAL NOT NULL,
   DEFAULT_ITINERARY_DURATION_MINUTES    INTEGER NOT NULL,
   REGION                                TEXT NOT NULL,
   IS_ALSO_TRANSPORTATION                INTEGER NOT NULL
);

CREATE TABLE Transportation (
   NAME                 TEXT NOT NULL PRIMARY KEY,
   IS_ALSO_ATTRACTION   INTEGER NOT NULL
);

CREATE TABLE AttractionHoursSchedule (
   ATTRACTION                      TEXT NOT NULL,
   SCHEDULE_START_DATE             TEXT NOT NULL,
   SCHEDULE_END_DATE               TEXT,
   WEEKDAY_START_TIME              TEXT NOT NULL,
   WEEKDAY_END_TIME                TEXT NOT NULL,
   WEEKEND_HOLIDAY_START_TIME      TEXT NOT NULL,
   WEEKEND_HOLIDAY_END_TIME        TEXT NOT NULL,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);
"""

VISIT_DATE = date( 2026, 6, 15 )

@pytest.fixture
def transportation_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( TRANSPORTATION_PROVIDER_SCHEMA )

   yield conn

   conn.close()

def _insert_zoomobile( conn: sqlite3.Connection ) -> None:
   conn.execute(
      """   INSERT INTO Attraction (
               NAME,
               FREE_WITH_ADMISSION,
               DESCRIPTION,
               INFO_LINK,
               HYPERLINK_TEXT,
               X_COORD,
               Y_COORD,
               DEFAULT_ITINERARY_DURATION_MINUTES,
               REGION,
               IS_ALSO_TRANSPORTATION
            )
            VALUES ( ?, 1, ?, ?, ?, ?, ?, ?, ?, 1 );
      """,
      (
         TransportationName.ZOOMOBILE,
         ZOOMOBILE_RIDE,
         'https://example.com',
         'Learn more',
         1.0,
         2.0,
         60,
         'Main Entrance',
      ),
   )
   conn.execute(
      """   INSERT INTO Transportation (
               NAME,
               IS_ALSO_ATTRACTION
            )
            VALUES ( ?, 1 );
      """,
      ( TransportationName.ZOOMOBILE, ),
   )
   conn.execute(
      """   INSERT INTO AttractionHoursSchedule (
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         TransportationName.ZOOMOBILE,
         DateValues.date_key_string( date( 2026, 1, 1 ) ),
         DateValues.date_key_string( date( 2026, 12, 31 ) ),
         TIME_10_00_AM,
         DateValues.display_time_string( time( 17, 0 ) ),
         TIME_10_00_AM,
         TIME_6_00_PM,
      ),
   )

def Test_FetchTransportationRecords_TestEmpty_ExpectEmptyList(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   transportation_records = TransportationProvider.fetch_transportation_records(
      transportation_provider_conn,
      VISIT_DATE )

   assert transportation_records == []


def Test_FetchTransportationRecords_TestPopulated_ExpectMappedFields(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   _insert_zoomobile( transportation_provider_conn )
   transportation_provider_conn.commit()

   records = TransportationProvider.fetch_transportation_records(
      transportation_provider_conn,
      VISIT_DATE )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.name == TransportationName.ZOOMOBILE
   assert record.is_also_attraction is True
   assert record.free_with_admission is True
   assert record.description == ZOOMOBILE_RIDE
   assert record.weekday_start_time == TIME_10_00_AM
   assert record.weekend_holiday_end_time == TIME_6_00_PM


def Test_FetchTransportationNames_TestEmpty_ExpectEmptyList(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   assert TransportationProvider.fetch_transportation_names( transportation_provider_conn ) == []


def Test_FetchTransportationNames_TestMultipleRows_ExpectSortedNames(
      transportation_provider_conn: sqlite3.Connection ) -> None:
   _insert_zoomobile( transportation_provider_conn )
   transportation_provider_conn.execute(
      """   INSERT INTO Transportation (
               NAME,
               IS_ALSO_ATTRACTION
            )
            VALUES ( ?, 0 );
      """,
      ( AERIAL_TRAM, ),
   )

   names = TransportationProvider.fetch_transportation_names( transportation_provider_conn )

   assert names == [ AERIAL_TRAM, TransportationName.ZOOMOBILE ]
