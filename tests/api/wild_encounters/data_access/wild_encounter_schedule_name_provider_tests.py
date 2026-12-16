from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.wild_encounters.data_access.wild_encounter_schedule_name_provider import WildEncounterScheduleNameProvider

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )
DATE_2026_09_30 = DateValues.date_key_string( date( 2026, 9, 30 ) )
DATE_2026_10_01 = DateValues.date_key_string( date( 2026, 10, 1 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
GIRAFFE = TestPlaces.encounters.GIRAFFE_ENCOUNTER
KANGAROO = 'Kangaroo Encounter'

WILD_ENCOUNTER_SCHEDULE_SCHEMA = """
CREATE TABLE WildEncounterSchedule (
   WILD_ENCOUNTER      TEXT NOT NULL,
   SCHEDULE_START_DATE TEXT NOT NULL,
   SCHEDULE_END_DATE   TEXT,
   ENCOUNTER_TIME      TEXT NOT NULL,
   PRIMARY KEY ( WILD_ENCOUNTER, ENCOUNTER_TIME, SCHEDULE_START_DATE )
);
"""


@pytest.fixture
def wild_encounter_schedule_name_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( WILD_ENCOUNTER_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def _insert_schedule(
      conn: sqlite3.Connection,
      *,
      wild_encounter: str,
      start_date: str,
      end_date: str | None,
      encounter_time: str = DateValues.display_time_string( time( 11, 0 ) ) ) -> None:
   conn.execute(
      """   INSERT INTO WildEncounterSchedule (
               WILD_ENCOUNTER,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               ENCOUNTER_TIME
            )
            VALUES ( ?, ?, ?, ? );
      """,
      (
         wild_encounter,
         start_date,
         end_date,
         encounter_time,
      ) )
   conn.commit()


def Test_FetchScheduledWildEncounterNames_TestEmpty_ExpectEmptyList(
      wild_encounter_schedule_name_conn: sqlite3.Connection ) -> None:
   scheduled_wild_encounter_names = WildEncounterScheduleNameProvider.fetch_scheduled_wild_encounter_names(
      wild_encounter_schedule_name_conn,
      TODAY )

   assert scheduled_wild_encounter_names == []


def Test_FetchScheduledWildEncounterNames_TestCurrentAndFuture_ExpectDistinctSortedEncounters(
      wild_encounter_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=KANGAROO,
      start_date=DATE_2026_10_01,
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=GIRAFFE,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=GIRAFFE,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30,
      encounter_time=DateValues.display_time_string( time( 14, 0 ) ) )
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=KANGAROO,
      start_date=DATE_2026_10_01,
      end_date=None,
      encounter_time=DateValues.display_time_string( time( 15, 30 ) ) )

   scheduled_wild_encounter_names = WildEncounterScheduleNameProvider.fetch_scheduled_wild_encounter_names(
      wild_encounter_schedule_name_conn,
      TODAY )

   assert scheduled_wild_encounter_names == [ GIRAFFE, KANGAROO ]


def Test_FetchScheduledWildEncounterNames_TestExpired_ExpectExcluded(
      wild_encounter_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=GIRAFFE,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   scheduled_wild_encounter_names = WildEncounterScheduleNameProvider.fetch_scheduled_wild_encounter_names(
      wild_encounter_schedule_name_conn,
      TODAY )

   assert scheduled_wild_encounter_names == []


def Test_FetchScheduledWildEncounterNames_TestEndingToday_ExpectIncluded(
      wild_encounter_schedule_name_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      wild_encounter_schedule_name_conn,
      wild_encounter=GIRAFFE,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   scheduled_wild_encounter_names = WildEncounterScheduleNameProvider.fetch_scheduled_wild_encounter_names(
      wild_encounter_schedule_name_conn,
      TODAY )

   assert scheduled_wild_encounter_names == [ GIRAFFE ]
