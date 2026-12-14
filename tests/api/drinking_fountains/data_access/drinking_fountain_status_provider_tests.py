from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.drinking_fountains.data_access.drinking_fountain_status_provider import DrinkingFountainStatusProvider
from api.shared.date_values import DateValues


START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
CLOSED_MESSAGE = 'Seasonal shutdown.'

DRINKING_FOUNTAIN_STATUS_SCHEMA = """
CREATE TABLE DrinkingFountainStatus (
   IS_CLOSED        INTEGER NOT NULL,
   START_DATE       TEXT,
   END_DATE         TEXT,
   CLOSED_MESSAGE   TEXT
);
"""


@pytest.fixture
def drinking_fountain_status_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( DRINKING_FOUNTAIN_STATUS_SCHEMA )

   yield conn

   conn.close()


def Test_FetchCurrentDrinkingFountainStatusRecord_TestEmptyTable_ExpectOpen(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   record = DrinkingFountainStatusProvider.fetch_current_drinking_fountain_status_record(
      drinking_fountain_status_conn )

   assert record.is_closed == 0
   assert record.start_date == None
   assert record.end_date == None
   assert record.closed_message == None


def Test_FetchCurrentDrinkingFountainStatusRecord_TestClosedRow_ExpectRow(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   drinking_fountain_status_conn.execute(
      """   INSERT INTO DrinkingFountainStatus (
               IS_CLOSED,
               START_DATE,
               END_DATE,
               CLOSED_MESSAGE
            )
            VALUES ( 1, ?, ?, ? );
      """,
      ( START_DATE, END_DATE, CLOSED_MESSAGE ),
   )

   record = DrinkingFountainStatusProvider.fetch_current_drinking_fountain_status_record(
      drinking_fountain_status_conn )

   assert record.is_closed == 1
   assert record.start_date == START_DATE
   assert record.end_date == END_DATE
   assert record.closed_message == CLOSED_MESSAGE


def Test_FetchDrinkingFountainStatusRecord_TestEmptyTable_ExpectNone(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   drinking_fountain_status_record = DrinkingFountainStatusProvider.fetch_drinking_fountain_status_record(
      drinking_fountain_status_conn )

   assert drinking_fountain_status_record is None


def Test_SaveDrinkingFountainStatus_TestClosedStatus_ExpectPersistsAndFetches(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   result = DrinkingFountainStatusProvider.save_drinking_fountain_status(
      drinking_fountain_status_conn,
      is_closed=True,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   assert result is True

   record = DrinkingFountainStatusProvider.fetch_drinking_fountain_status_record(
      drinking_fountain_status_conn )

   assert record is not None
   assert record.is_closed == 1
   assert record.start_date == START_DATE
   assert record.end_date == END_DATE
   assert record.closed_message == CLOSED_MESSAGE


def Test_DeleteStatus_TestClosedStatus_ExpectRemoved(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   DrinkingFountainStatusProvider.save_drinking_fountain_status(
      drinking_fountain_status_conn,
      is_closed=True,
      start_date=START_DATE,
      end_date=END_DATE,
      message=CLOSED_MESSAGE )

   result = DrinkingFountainStatusProvider.delete_drinking_fountain_status(
      drinking_fountain_status_conn )

   assert result is True
   assert DrinkingFountainStatusProvider.fetch_drinking_fountain_status_record(
      drinking_fountain_status_conn ) == None


def Test_DeleteStatus_TestEmptyTable_ExpectFalse(
      drinking_fountain_status_conn: sqlite3.Connection ) -> None:
   result = DrinkingFountainStatusProvider.delete_drinking_fountain_status(
      drinking_fountain_status_conn )

   assert result is False
