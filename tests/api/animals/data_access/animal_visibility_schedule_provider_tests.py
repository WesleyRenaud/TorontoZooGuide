from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_visibility_schedule_provider import AnimalVisibilityScheduleProvider
from api.shared.date_values import DateValues

DATE_2026_11_02 = DateValues.date_key_string( date( 2026, 11, 2 ) )
DATE_2026_12_02 = DateValues.date_key_string( date( 2026, 12, 2 ) )
LION_HOURS = 'Lion hours.'
TIGER_HOURS = 'Tiger hours.'
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )

LION = TestPlaces.animals.AFRICAN_LION
TIGER = TestPlaces.animals.AMUR_TIGER
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
EURASIA = TestPlaces.exhibits.EURASIA_WILDS

ANIMAL_VISIBILITY_SCHEDULE_SCHEMA = """
CREATE TABLE AnimalVisibilitySchedule (
   SPECIES              TEXT NOT NULL,
   EXHIBIT              TEXT NOT NULL,
   SCHEDULE_START_DATE  TEXT,
   SCHEDULE_END_DATE    TEXT,
   DAILY_START_TIME     TEXT,
   DAILY_END_TIME       TEXT,
   VIEWING_MESSAGE      TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT )
);
"""


@pytest.fixture
def visibility_schedule_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_VISIBILITY_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def _insert_schedule(
      conn: sqlite3.Connection,
      species: str,
      exhibit: str,
      start_date: str | None,
      end_date: str | None,
      opens: str,
      closes: str,
      message: str ) -> None:
   conn.execute(
      """   INSERT INTO AnimalVisibilitySchedule (
               SPECIES,
               EXHIBIT,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               DAILY_START_TIME,
               DAILY_END_TIME,
               VIEWING_MESSAGE
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         species,
         exhibit,
         start_date,
         end_date,
         opens,
         closes,
         message,
      ) )
   conn.commit()


def Test_FetchAnimalVisibilitySchedules_TestEmpty_ExpectEmptyList(
      visibility_schedule_conn: sqlite3.Connection ) -> None:
   schedules = AnimalVisibilityScheduleProvider.fetch_animal_visibility_schedules(
      visibility_schedule_conn )

   assert schedules == []


def Test_FetchAnimalVisibilitySchedules_TestOpenAndDated_ExpectBothRows(
      visibility_schedule_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      visibility_schedule_conn,
      TIGER,
      EURASIA,
      DATE_2026_11_02,
      DATE_2026_12_02,
      DateValues.display_time_string( time( 10, 0 ) ),
      DateValues.display_time_string( time( 14, 0 ) ),
      TIGER_HOURS,
   )
   _insert_schedule(
      visibility_schedule_conn,
      LION,
      SAVANNA,
      None,
      None,
      TIME_9_00_AM,
      TIME_11_00_AM,
      LION_HOURS,
   )

   schedules = AnimalVisibilityScheduleProvider.fetch_animal_visibility_schedules(
      visibility_schedule_conn )

   assert [ ( item.species, item.exhibit ) for item in schedules ] == [
      ( LION, SAVANNA ),
      ( TIGER, EURASIA ),
   ]
   assert schedules[ 0 ].start_date == None
   assert schedules[ 0 ].end_date == None
   assert schedules[ 0 ].daily_start_time == TIME_9_00_AM
   assert schedules[ 0 ].daily_end_time == TIME_11_00_AM
   assert schedules[ 0 ].message == LION_HOURS
   assert schedules[ 1 ].start_date == DATE_2026_11_02
   assert schedules[ 1 ].end_date == DATE_2026_12_02
   assert schedules[ 1 ].message == TIGER_HOURS
