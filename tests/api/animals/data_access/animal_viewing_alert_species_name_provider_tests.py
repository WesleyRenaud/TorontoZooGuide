from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_viewing_alert_species_name_provider import AnimalViewingAlertSpeciesNameProvider
from api.shared.date_values import DateValues

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
LION = TestPlaces.animals.AFRICAN_LION
TIGER = TestPlaces.animals.AMUR_TIGER
GIRAFFE = 'Giraffe'
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
EURASIA = TestPlaces.exhibits.EURASIA_WILDS

ANIMAL_VIEWING_ALERT_SCHEMA = """
CREATE TABLE AnimalViewingAlert (
   SPECIES              TEXT NOT NULL,
   EXHIBIT              TEXT NOT NULL,
   ALERT_MESSAGE        TEXT,
   ALERT_START_DATE     TEXT,
   ALERT_END_DATE       TEXT,
   PRIMARY KEY ( SPECIES, EXHIBIT )
);
"""


@pytest.fixture
def viewing_alert_species_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_VIEWING_ALERT_SCHEMA )

   yield conn

   conn.close()


def _insert_alert(
      conn: sqlite3.Connection,
      *,
      species: str,
      exhibit: str,
      start_date: str | None,
      end_date: str | None ) -> None:
   conn.execute(
      """   INSERT INTO AnimalViewingAlert (
               SPECIES,
               EXHIBIT,
               ALERT_MESSAGE,
               ALERT_START_DATE,
               ALERT_END_DATE
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      (
         species,
         exhibit,
         'May be difficult to spot.',
         start_date,
         end_date,
      ) )
   conn.commit()


def Test_FetchViewingAlertSpeciesNames_TestEmpty_ExpectEmptyList(
      viewing_alert_species_conn: sqlite3.Connection ) -> None:
   viewing_alert_species_names = AnimalViewingAlertSpeciesNameProvider.fetch_viewing_alert_species_names(
      viewing_alert_species_conn,
      TODAY )

   assert viewing_alert_species_names == []


def Test_FetchViewingAlertSpeciesNames_TestCurrentAndFuture_ExpectIncluded(
      viewing_alert_species_conn: sqlite3.Connection ) -> None:
   _insert_alert(
      viewing_alert_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=DateValues.date_key_string( date( 2026, 9, 30 ) ) )
   _insert_alert(
      viewing_alert_species_conn,
      species=TIGER,
      exhibit=EURASIA,
      start_date=DateValues.date_key_string( date( 2026, 10, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )
   _insert_alert(
      viewing_alert_species_conn,
      species=GIRAFFE,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=None )

   viewing_alert_species_names = AnimalViewingAlertSpeciesNameProvider.fetch_viewing_alert_species_names(
      viewing_alert_species_conn,
      TODAY )

   assert viewing_alert_species_names == [ LION, TIGER, GIRAFFE ]


def Test_FetchViewingAlertSpeciesNames_TestExpired_ExpectExcluded(
      viewing_alert_species_conn: sqlite3.Connection ) -> None:
   _insert_alert(
      viewing_alert_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   viewing_alert_species_names = AnimalViewingAlertSpeciesNameProvider.fetch_viewing_alert_species_names(
      viewing_alert_species_conn,
      TODAY )

   assert viewing_alert_species_names == []


def Test_FetchViewingAlertSpeciesNames_TestEndingToday_ExpectIncluded(
      viewing_alert_species_conn: sqlite3.Connection ) -> None:
   _insert_alert(
      viewing_alert_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   viewing_alert_species_names = AnimalViewingAlertSpeciesNameProvider.fetch_viewing_alert_species_names(
      viewing_alert_species_conn,
      TODAY )

   assert viewing_alert_species_names == [ LION ]


def Test_FetchViewingAlertSpeciesNamesInExhibit_TestMatchingExhibit_ExpectMatchingExhibit(
      viewing_alert_species_conn: sqlite3.Connection ) -> None:
   _insert_alert(
      viewing_alert_species_conn,
      species=LION,
      exhibit=SAVANNA,
      start_date=DATE_2026_09_01,
      end_date=None )
   _insert_alert(
      viewing_alert_species_conn,
      species=TIGER,
      exhibit=EURASIA,
      start_date=DATE_2026_09_01,
      end_date=None )

   viewing_alert_species_names_in_exhibit = AnimalViewingAlertSpeciesNameProvider.fetch_viewing_alert_species_names_in_exhibit(
      viewing_alert_species_conn,
      TODAY,
      SAVANNA )

   assert viewing_alert_species_names_in_exhibit == [ LION ]
