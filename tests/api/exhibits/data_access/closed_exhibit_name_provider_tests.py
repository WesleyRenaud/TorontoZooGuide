from __future__ import annotations

from datetime import date
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.exhibits.data_access.closed_exhibit_name_provider import ClosedExhibitNameProvider
from api.shared.date_values import DateValues

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )
DATE_2026_09_30 = DateValues.date_key_string( date( 2026, 9, 30 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
EURASIA = TestPlaces.exhibits.EURASIA_WILDS
KIDS_ZOO = TestPlaces.exhibits.KIDS_ZOO

EXHIBIT_STATUS_SCHEMA = """
CREATE TABLE ExhibitStatus (
   EXHIBIT             TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED           INTEGER NOT NULL,
   CLOSED_MESSAGE      TEXT,
   CLOSED_START        TEXT,
   CLOSED_END          TEXT,
   CLOSED_FOR_SEASON   INTEGER NOT NULL DEFAULT 0
);
"""


@pytest.fixture
def closed_exhibit_name_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( EXHIBIT_STATUS_SCHEMA )

   yield conn

   conn.close()


def _insert_status(
      conn: sqlite3.Connection,
      *,
      exhibit: str,
      is_closed: int,
      start_date: str | None,
      end_date: str | None,
      is_closed_for_season: int = 0 ) -> None:
   conn.execute(
      """   INSERT INTO ExhibitStatus (
               EXHIBIT,
               IS_CLOSED,
               CLOSED_MESSAGE,
               CLOSED_START,
               CLOSED_END,
               CLOSED_FOR_SEASON
            )
            VALUES ( ?, ?, ?, ?, ?, ? );
      """,
      (
         exhibit,
         is_closed,
         'Closed for maintenance.',
         start_date,
         end_date,
         is_closed_for_season,
      ) )
   conn.commit()


def Test_FetchClosedExhibitNames_TestEmpty_ExpectEmptyList(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == []


def Test_FetchClosedExhibitNames_TestCurrentAndFuture_ExpectDistinctSortedExhibits(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=SAVANNA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=EURASIA,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 10, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == [ SAVANNA, EURASIA ]


def Test_FetchClosedExhibitNames_TestExpired_ExpectExcluded(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=SAVANNA,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == []


def Test_FetchClosedExhibitNames_TestEndingToday_ExpectIncluded(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=SAVANNA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == [ SAVANNA ]


def Test_FetchClosedExhibitNames_TestOpenRow_ExpectExcluded(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=KIDS_ZOO,
      is_closed=0,
      start_date=DATE_2026_09_01,
      end_date=None )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == []


def Test_FetchClosedExhibitNames_TestMixedSeasonClosures_ExpectAllWhenNotSeasonOnly(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=SAVANNA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=KIDS_ZOO,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=None,
      is_closed_for_season=1 )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=False )

   assert closed_exhibit_names == [ SAVANNA, KIDS_ZOO ]


def Test_FetchClosedExhibitNames_TestMixedSeasonClosures_ExpectSeasonOnly(
      closed_exhibit_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=SAVANNA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DATE_2026_09_30 )
   _insert_status(
      closed_exhibit_name_conn,
      exhibit=KIDS_ZOO,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=None,
      is_closed_for_season=1 )

   closed_exhibit_names = ClosedExhibitNameProvider.fetch_closed_exhibit_names(
      closed_exhibit_name_conn,
      TODAY,
      for_season_only=True )

   assert closed_exhibit_names == [ KIDS_ZOO ]
