from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_visibility_schedule_species_name_provider import AnimalVisibilityScheduleSpeciesNameProvider
from api.shared.date_values import DateValues

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
LION = TestPlaces.animals.AFRICAN_LION
TIGER = TestPlaces.animals.AMUR_TIGER
GIRAFFE = 'Giraffe'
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
def visibility_schedule_species_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_VISIBILITY_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def _insert_schedule(
      conn: sqlite3.Connection,
      *,
      species: str,
      exhibit: str,
      start_date: str | None,
      end_date: str | None ) -> None:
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
         DateValues.time_key_string( time( 9, 0 ) ),
         DateValues.time_key_string( time( 11, 0 ) ),
         'Limited viewing.',
      ) )
   conn.commit()


def Test_FetchVisibilityScheduleSpeciesNames_TestEmpty_ExpectEmptyList(
      visibility_schedule_species_conn: sqlite3.Connection ) -> None:
   visibility_schedule_species_names = AnimalVisibilityScheduleSpeciesNameProvider.fetch_visibility_schedule_species_names(
      visibility_schedule_species_conn,
      TODAY )

   assert visibility_schedule_species_names == []


def Test_FetchVisibilityScheduleSpeciesNames_TestCurrentAndFuture_ExpectIncluded(
      visibility_schedule_species_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      visibility_schedule_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=DateValues.date_key_string( date( 2026, 9, 30 ) ) )
   _insert_schedule(
      visibility_schedule_species_conn,
      species=TIGER,
      exhibit=EURASIA,
      start_date=DateValues.date_key_string( date( 2026, 10, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )
   _insert_schedule(
      visibility_schedule_species_conn,
      species=GIRAFFE,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=None )

   visibility_schedule_species_names = AnimalVisibilityScheduleSpeciesNameProvider.fetch_visibility_schedule_species_names(
      visibility_schedule_species_conn,
      TODAY )

   assert visibility_schedule_species_names == [ LION, TIGER, GIRAFFE ]


def Test_FetchVisibilityScheduleSpeciesNames_TestExpired_ExpectExcluded(
      visibility_schedule_species_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      visibility_schedule_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   visibility_schedule_species_names = AnimalVisibilityScheduleSpeciesNameProvider.fetch_visibility_schedule_species_names(
      visibility_schedule_species_conn,
      TODAY )

   assert visibility_schedule_species_names == []


def Test_FetchVisibilityScheduleSpeciesNames_TestEndingToday_ExpectIncluded(
      visibility_schedule_species_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      visibility_schedule_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   visibility_schedule_species_names = AnimalVisibilityScheduleSpeciesNameProvider.fetch_visibility_schedule_species_names(
      visibility_schedule_species_conn,
      TODAY )

   assert visibility_schedule_species_names == [ LION ]


def Test_FetchVisibilityScheduleSpeciesNamesInExhibit_TestMatchingExhibit_ExpectMatchingExhibit(
      visibility_schedule_species_conn: sqlite3.Connection ) -> None:
   _insert_schedule(
      visibility_schedule_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=None )
   _insert_schedule(
      visibility_schedule_species_conn,
      species=TIGER,
      exhibit=EURASIA,
      start_date=DATE_2026_09_01,
      end_date=None )

   visibility_schedule_species_names_in_exhibit = AnimalVisibilityScheduleSpeciesNameProvider.fetch_visibility_schedule_species_names_in_exhibit(
      visibility_schedule_species_conn,
      TODAY,
      SAVANNA )

   assert visibility_schedule_species_names_in_exhibit == [ LION ]
