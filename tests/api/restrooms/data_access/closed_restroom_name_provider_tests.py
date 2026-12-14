from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restrooms.data_access.closed_restroom_name_provider import ClosedRestroomNameProvider
from api.shared.date_values import DateValues

DATE_2026_09_01 = DateValues.date_key_string( date( 2026, 9, 1 ) )

TODAY = DateValues.date_key_string( date( 2026, 9, 16 ) )
AFRICA = 'Africa Restaurant Restroom'
ENTRANCE = 'Entrance Restroom'
SPLASH = 'Splash Island Restroom'

RESTROOM_STATUS_SCHEMA = """
CREATE TABLE RestroomStatus (
   RESTROOM         TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED        INTEGER NOT NULL,
   CLOSED_MESSAGE   TEXT,
   CLOSED_START     TEXT,
   CLOSED_END       TEXT
);
"""


@pytest.fixture
def closed_restroom_name_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTROOM_STATUS_SCHEMA )

   yield conn

   conn.close()


def _insert_status(
      conn: sqlite3.Connection,
      *,
      restroom: str,
      is_closed: int,
      start_date: str | None,
      end_date: str | None ) -> None:
   conn.execute(
      """   INSERT INTO RestroomStatus (
               RESTROOM,
               IS_CLOSED,
               CLOSED_MESSAGE,
               CLOSED_START,
               CLOSED_END
            )
            VALUES ( ?, ?, ?, ?, ? );
      """,
      (
         restroom,
         is_closed,
         'Closed for maintenance.',
         start_date,
         end_date,
      ) )
   conn.commit()


def Test_FetchClosedRestroomNames_TestEmpty_ExpectEmptyList(
      closed_restroom_name_conn: sqlite3.Connection ) -> None:
   closed_restroom_names = ClosedRestroomNameProvider.fetch_closed_restroom_names(
      closed_restroom_name_conn,
      TODAY )

   assert closed_restroom_names == []


def Test_FetchClosedRestroomNames_TestCurrentAndFuture_ExpectDistinctSortedRestrooms(
      closed_restroom_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_restroom_name_conn,
      restroom=AFRICA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=DateValues.date_key_string( date( 2026, 9, 30 ) ) )
   _insert_status(
      closed_restroom_name_conn,
      restroom=ENTRANCE,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 10, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 10, 15 ) ) )

   closed_restroom_names = ClosedRestroomNameProvider.fetch_closed_restroom_names(
      closed_restroom_name_conn,
      TODAY )

   assert closed_restroom_names == [ AFRICA, ENTRANCE ]


def Test_FetchClosedRestroomNames_TestExpired_ExpectExcluded(
      closed_restroom_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_restroom_name_conn,
      restroom=AFRICA,
      is_closed=1,
      start_date=DateValues.date_key_string( date( 2026, 8, 1 ) ),
      end_date=DateValues.date_key_string( date( 2026, 9, 15 ) ) )

   closed_restroom_names = ClosedRestroomNameProvider.fetch_closed_restroom_names(
      closed_restroom_name_conn,
      TODAY )

   assert closed_restroom_names == []


def Test_FetchClosedRestroomNames_TestEndingToday_ExpectIncluded(
      closed_restroom_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_restroom_name_conn,
      restroom=AFRICA,
      is_closed=1,
      start_date=DATE_2026_09_01,
      end_date=TODAY )

   closed_restroom_names = ClosedRestroomNameProvider.fetch_closed_restroom_names(
      closed_restroom_name_conn,
      TODAY )

   assert closed_restroom_names == [ AFRICA ]


def Test_FetchClosedRestroomNames_TestOpenRow_ExpectExcluded(
      closed_restroom_name_conn: sqlite3.Connection ) -> None:
   _insert_status(
      closed_restroom_name_conn,
      restroom=SPLASH,
      is_closed=0,
      start_date=DATE_2026_09_01,
      end_date=None )

   closed_restroom_names = ClosedRestroomNameProvider.fetch_closed_restroom_names(
      closed_restroom_name_conn,
      TODAY )

   assert closed_restroom_names == []
