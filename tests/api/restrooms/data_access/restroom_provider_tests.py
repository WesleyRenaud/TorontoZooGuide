from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restrooms.data_access.restroom_provider import RestroomProvider
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_06_10 = DateValues.date_key_string( date( 2026, 6, 10 ) )
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )
DATE_2026_06_30 = DateValues.date_key_string( date( 2026, 6, 30 ) )
LIMITED_STALLS = 'Limited stalls.'
OUT_OF_ORDER = 'Out of order.'

RESTROOM_A = 'Entrance Restroom'
RESTROOM_B = 'Africa Restroom'

RESTROOM_PROVIDER_SCHEMA = """
CREATE TABLE Restroom (
   TITLE    TEXT  NOT NULL PRIMARY KEY,
   X_COORD  REAL  NOT NULL,
   Y_COORD  REAL  NOT NULL
);

CREATE TABLE RestroomStatus (
   RESTROOM         TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED        INTEGER NOT NULL,
   CLOSED_MESSAGE   TEXT,
   CLOSED_START     TEXT,
   CLOSED_END       TEXT
);

CREATE TABLE RestroomAlert (
   RESTROOM          TEXT NOT NULL PRIMARY KEY,
   ALERT_MESSAGE     TEXT NOT NULL,
   ALERT_START_DATE  TEXT,
   ALERT_END_DATE    TEXT
);
"""


@pytest.fixture
def restroom_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTROOM_PROVIDER_SCHEMA )

   yield conn

   conn.close()


def _insert_restroom(
      conn: sqlite3.Connection,
      *,
      title: str,
      x_coord: float = 1.0,
      y_coord: float = 2.0 ) -> None:
   conn.execute(
      """   INSERT INTO Restroom ( TITLE, X_COORD, Y_COORD )
            VALUES ( ?, ?, ? );
      """,
      ( title, x_coord, y_coord ),
   )


def Test_FetchRestroomNames_TestEmpty_ExpectEmptyList(
      restroom_provider_conn: sqlite3.Connection ) -> None:
   restroom_names = RestroomProvider.fetch_restroom_names( restroom_provider_conn )

   assert restroom_names == []


def Test_FetchRestroomNames_TestPopulated_ExpectTitles(
      restroom_provider_conn: sqlite3.Connection ) -> None:
   _insert_restroom( restroom_provider_conn, title=RESTROOM_A )
   _insert_restroom( restroom_provider_conn, title=RESTROOM_B )
   restroom_provider_conn.commit()

   names = RestroomProvider.fetch_restroom_names( restroom_provider_conn )

   assert set( names ) == { RESTROOM_A, RESTROOM_B }


def Test_FetchRestroomRecords_TestEmpty_ExpectEmptyList(
      restroom_provider_conn: sqlite3.Connection ) -> None:
   restroom_records = RestroomProvider.fetch_restroom_records( restroom_provider_conn )

   assert restroom_records == []


def Test_FetchRestroomRecords_TestWithoutStatusOrAlert_ExpectNullJoinedFields(
      restroom_provider_conn: sqlite3.Connection ) -> None:
   _insert_restroom(
      restroom_provider_conn,
      title=RESTROOM_A,
      x_coord=10.5,
      y_coord=20.5 )
   restroom_provider_conn.commit()

   records = RestroomProvider.fetch_restroom_records( restroom_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.title == RESTROOM_A
   assert record.x_coord == 10.5
   assert record.y_coord == 20.5
   assert record.is_closed is None
   assert record.closed_message is None
   assert record.closed_start is None
   assert record.closed_end is None
   assert record.alert_message is None
   assert record.alert_start_date is None
   assert record.alert_end_date is None


def Test_FetchRestroomRecords_TestWithStatusAndAlert_ExpectJoinedFields(
      restroom_provider_conn: sqlite3.Connection ) -> None:
   _insert_restroom( restroom_provider_conn, title=RESTROOM_A )
   _insert_restroom( restroom_provider_conn, title=RESTROOM_B )
   restroom_provider_conn.execute(
      """   INSERT INTO RestroomStatus (
               RESTROOM, IS_CLOSED, CLOSED_MESSAGE, CLOSED_START, CLOSED_END
            ) VALUES ( ?, ?, ?, ?, ? );
      """,
      ( RESTROOM_A, 1, OUT_OF_ORDER, DATE_2026_06_01, DATE_2026_06_30 ),
   )
   restroom_provider_conn.execute(
      """   INSERT INTO RestroomAlert (
               RESTROOM, ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            ) VALUES ( ?, ?, ?, ? );
      """,
      ( RESTROOM_A, LIMITED_STALLS, DATE_2026_06_10, DATE_2026_06_20 ),
   )
   restroom_provider_conn.commit()

   records = RestroomProvider.fetch_restroom_records( restroom_provider_conn )
   by_title = { record.title: record for record in records }

   assert set( by_title ) == { RESTROOM_A, RESTROOM_B }
   assert by_title[ RESTROOM_A ].is_closed == 1
   assert by_title[ RESTROOM_A ].closed_message == OUT_OF_ORDER
   assert by_title[ RESTROOM_A ].closed_start == DATE_2026_06_01
   assert by_title[ RESTROOM_A ].closed_end == DATE_2026_06_30
   assert by_title[ RESTROOM_A ].alert_message == LIMITED_STALLS
   assert by_title[ RESTROOM_A ].alert_start_date == DATE_2026_06_10
   assert by_title[ RESTROOM_A ].alert_end_date == DATE_2026_06_20
   assert by_title[ RESTROOM_B ].is_closed is None
   assert by_title[ RESTROOM_B ].alert_message is None
