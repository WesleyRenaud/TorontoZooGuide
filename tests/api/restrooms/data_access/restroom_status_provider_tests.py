from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restrooms.data_access.restroom_status_provider import RestroomStatusProvider
from api.shared.date_values import DateValues

DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
UPDATED_CLOSURE = 'Updated closure.'

RESTROOM = 'Entrance Restroom'
CLOSED_MESSAGE = 'Out of order.'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )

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
def restroom_status_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTROOM_STATUS_SCHEMA )

   yield conn

   conn.close()


def Test_SaveClosedStatus_TestNewRestroom_ExpectPersistsClosedRow(
      restroom_status_conn: sqlite3.Connection ) -> None:
   result = RestroomStatusProvider.save_closed_status(
      restroom_status_conn,
      restroom=RESTROOM,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   assert result is True

   row = restroom_status_conn.execute(
      """   SELECT RESTROOM, IS_CLOSED, CLOSED_MESSAGE, CLOSED_START, CLOSED_END
            FROM RestroomStatus
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchone()

   assert tuple( row ) == ( RESTROOM, 1, CLOSED_MESSAGE, START_DATE, END_DATE )


def Test_SaveOpenStatus_TestPreviouslyClosedRestroom_ExpectClearsClosedMessage(
      restroom_status_conn: sqlite3.Connection ) -> None:
   RestroomStatusProvider.save_closed_status(
      restroom_status_conn,
      restroom=RESTROOM,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   result = RestroomStatusProvider.save_open_status(
      restroom_status_conn,
      restroom=RESTROOM,
      start_date=START_DATE,
      end_date=END_DATE )

   assert result is True

   row = restroom_status_conn.execute(
      """   SELECT IS_CLOSED, CLOSED_MESSAGE, CLOSED_START, CLOSED_END
            FROM RestroomStatus
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchone()

   assert tuple( row ) == ( 0, None, START_DATE, END_DATE )


def Test_SaveClosedStatus_TestExistingRow_ExpectUpdatesClosedFields(
      restroom_status_conn: sqlite3.Connection ) -> None:
   RestroomStatusProvider.save_open_status(
      restroom_status_conn,
      restroom=RESTROOM,
      start_date=START_DATE,
      end_date=END_DATE )

   result = RestroomStatusProvider.save_closed_status(
      restroom_status_conn,
      restroom=RESTROOM,
      start_date=DATE_2026_07_01,
      end_date=DATE_2026_07_15,
      message=UPDATED_CLOSURE )

   assert result is True

   row = restroom_status_conn.execute(
      """   SELECT IS_CLOSED, CLOSED_MESSAGE, CLOSED_START, CLOSED_END
            FROM RestroomStatus
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchone()

   assert tuple( row ) == ( 1, UPDATED_CLOSURE, DATE_2026_07_01, DATE_2026_07_15 )
