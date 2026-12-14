from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restrooms.data_access.restroom_alert_provider import RestroomAlertProvider
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
UPDATED_ALERT = 'Updated alert.'

RESTROOM = 'Entrance Restroom'
ALERT_START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
ALERT_END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Paper towels unavailable.'

RESTROOM_ALERT_SCHEMA = """
CREATE TABLE RestroomAlert (
   RESTROOM             TEXT NOT NULL PRIMARY KEY,
   ALERT_MESSAGE        TEXT,
   ALERT_START_DATE     TEXT,
   ALERT_END_DATE       TEXT
);
"""


@pytest.fixture
def restroom_alert_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTROOM_ALERT_SCHEMA )

   yield conn

   conn.close()


def Test_SaveAlert_TestNewAlert_ExpectPersistsRow(
      restroom_alert_conn: sqlite3.Connection ) -> None:
   result = RestroomAlertProvider.save_alert(
      restroom_alert_conn,
      restroom=RESTROOM,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   assert result is True

   row = restroom_alert_conn.execute(
      """   SELECT RESTROOM, ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            FROM RestroomAlert
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchone()

   assert tuple( row ) == ( RESTROOM, MESSAGE, ALERT_START_DATE, ALERT_END_DATE )


def Test_SaveAlert_TestExistingAlert_ExpectReplacesRow(
      restroom_alert_conn: sqlite3.Connection ) -> None:
   RestroomAlertProvider.save_alert(
      restroom_alert_conn,
      restroom=RESTROOM,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   result = RestroomAlertProvider.save_alert(
      restroom_alert_conn,
      restroom=RESTROOM,
      alert_start_date=DATE_2026_07_01,
      alert_end_date=DATE_2026_07_15,
      message=UPDATED_ALERT )

   assert result is True

   rows = restroom_alert_conn.execute(
      """   SELECT ALERT_MESSAGE, ALERT_START_DATE, ALERT_END_DATE
            FROM RestroomAlert
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchall()

   assert len( rows ) == 1
   assert tuple( rows[ Position.FIRST ] ) == ( UPDATED_ALERT, DATE_2026_07_01, DATE_2026_07_15 )


def Test_DeleteAlert_TestExistingAlert_ExpectRemovesRow(
      restroom_alert_conn: sqlite3.Connection ) -> None:
   RestroomAlertProvider.save_alert(
      restroom_alert_conn,
      restroom=RESTROOM,
      alert_start_date=ALERT_START_DATE,
      alert_end_date=ALERT_END_DATE,
      message=MESSAGE )

   result = RestroomAlertProvider.delete_alert(
      restroom_alert_conn,
      restroom=RESTROOM )

   assert result is True

   row = restroom_alert_conn.execute(
      """   SELECT 1
            FROM RestroomAlert
            WHERE RESTROOM = ?;
      """,
      ( RESTROOM, ) ).fetchone()

   assert row is None


def Test_DeleteAlert_TestMissingAlert_ExpectFalse(
      restroom_alert_conn: sqlite3.Connection ) -> None:
   result = RestroomAlertProvider.delete_alert(
      restroom_alert_conn,
      restroom=RESTROOM )

   assert result is False
