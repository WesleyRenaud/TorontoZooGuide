from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.data_access.animal_off_display_viewing_scope_provider import AnimalOffDisplayViewingScopeProvider
from api.animals.domain.animal_viewing_scope import AnimalViewingScope
from api.shared.date_values import DateValues

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
ORANGUTAN = TestPlaces.animals.SUMATRAN_ORANGUTAN
PAVILION = TestPlaces.exhibits.INDO_MALAYA_PAVILION

ANIMAL_STATUS_SCHEMA = """
CREATE TABLE AnimalStatus (
   SPECIES              TEXT NOT NULL,
   EXHIBIT              TEXT NOT NULL,
   VIEWING_SCOPE        TEXT NOT NULL,
   IS_OFF_DISPLAY       INTEGER NOT NULL,
   OFF_DISPLAY_START    TEXT,
   OFF_DISPLAY_END      TEXT,
   OFF_DISPLAY_MESSAGE  TEXT,
   OFF_DISPLAY_FOR_SEASON INTEGER NOT NULL DEFAULT 0,
   PRIMARY KEY ( SPECIES, EXHIBIT, VIEWING_SCOPE )
);
"""


@pytest.fixture
def off_display_scope_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ANIMAL_STATUS_SCHEMA )

   yield conn

   conn.close()


def _insert_status(
      conn: sqlite3.Connection,
      *,
      species: str,
      exhibit: str,
      viewing_scope: str,
      is_off_display: int = 1,
      is_off_display_for_season: int = 0,
      start_date: str | None,
      end_date: str | None ) -> None:
   conn.execute(
      """   INSERT INTO AnimalStatus (
               SPECIES,
               EXHIBIT,
               VIEWING_SCOPE,
               IS_OFF_DISPLAY,
               OFF_DISPLAY_START,
               OFF_DISPLAY_END,
               OFF_DISPLAY_MESSAGE,
               OFF_DISPLAY_FOR_SEASON
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         species,
         exhibit,
         viewing_scope,
         is_off_display,
         start_date,
         end_date,
         'Off display.',
         is_off_display_for_season,
      ) )
   conn.commit()


def Test_FetchOffDisplayViewingScopes_TestEmpty_ExpectEmptyList(
      off_display_scope_conn: sqlite3.Connection ) -> None:
   off_display_viewing_scopes = AnimalOffDisplayViewingScopeProvider.fetch_off_display_viewing_scopes(
      off_display_scope_conn,
      TODAY,
      ORANGUTAN,
      PAVILION,
      for_season_only=False )

   assert off_display_viewing_scopes == []


def Test_FetchOffDisplayViewingScopes_TestCurrentClosedEnclosures_ExpectThoseScopes(
      off_display_scope_conn: sqlite3.Connection ) -> None:
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope=TestPlaces.enclosures.OUTDOOR,
      start_date=DATE_2026_09_01,
      end_date=None )
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope=TestPlaces.enclosures.INDOOR,
      start_date=DATE_2026_09_01,
      end_date=DateValues.date_key_string( date( 2026, 9, 30 ) ) )
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope='Yard',
      is_off_display=0,
      start_date=DATE_2026_09_01,
      end_date=None )
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope='Expired',
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )
   _insert_status(
      off_display_scope_conn,
      species=TestPlaces.animals.AFRICAN_LION,
      exhibit=TestPlaces.exhibits.AFRICA_SAVANNA,
      viewing_scope='',
      start_date=DATE_2026_09_01,
      end_date=None )

   off_display_viewing_scopes = AnimalOffDisplayViewingScopeProvider.fetch_off_display_viewing_scopes(
      off_display_scope_conn,
      TODAY,
      ORANGUTAN,
      PAVILION,
      for_season_only=False )

   assert off_display_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( TestPlaces.enclosures.INDOOR ),
      AnimalViewingScope.from_enclosure_name( TestPlaces.enclosures.OUTDOOR ),
   ]


def Test_FetchOffDisplayViewingScopes_TestEndingToday_ExpectIncluded(
      off_display_scope_conn: sqlite3.Connection ) -> None:
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope='',
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   off_display_viewing_scopes = AnimalOffDisplayViewingScopeProvider.fetch_off_display_viewing_scopes(
      off_display_scope_conn,
      TODAY,
      ORANGUTAN,
      PAVILION,
      for_season_only=False )

   assert off_display_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( None ),
   ]


def Test_FetchOffDisplayViewingScopes_TestForSeasonOnly_ExpectSeasonScopesOnly(
      off_display_scope_conn: sqlite3.Connection ) -> None:
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope=TestPlaces.enclosures.OUTDOOR,
      is_off_display_for_season=1,
      start_date=DATE_2026_09_01,
      end_date=None )
   _insert_status(
      off_display_scope_conn,
      species=ORANGUTAN,
      exhibit=PAVILION,
      viewing_scope=TestPlaces.enclosures.INDOOR,
      start_date=DATE_2026_09_01,
      end_date=None )

   off_display_viewing_scopes = AnimalOffDisplayViewingScopeProvider.fetch_off_display_viewing_scopes(
      off_display_scope_conn,
      TODAY,
      ORANGUTAN,
      PAVILION,
      for_season_only=True )

   assert off_display_viewing_scopes == [
      AnimalViewingScope.from_enclosure_name( TestPlaces.enclosures.OUTDOOR ),
   ]
