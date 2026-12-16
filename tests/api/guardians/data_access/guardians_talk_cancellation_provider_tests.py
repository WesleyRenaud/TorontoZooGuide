from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.cancellations.guardians_talk_cancellation_input import GuardiansTalkCancellationInput
from api.guardians.data_access.guardians_talk_cancellation_provider import GuardiansTalkCancellationProvider
from api.shared.date_values import DateValues


TALK_NAME = TestPlaces.animals.AFRICAN_LION
LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )
SECOND_TALK_TIME = DateValues.display_time_string( time( 14, 0 ) )
CANCELLATION_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )
OTHER_DATE = DateValues.date_key_string( date( 2026, 6, 20 ) )

CANCELLATION_PROVIDER_SCHEMA = """
CREATE TABLE GuardiansTalkCancellation (
   TALK_NAME         TEXT NOT NULL,
   LOCATION          TEXT NOT NULL,
   ENCLOSURE_NAME    TEXT,
   CANCELLATION_DATE DATE NOT NULL,
   TALK_TIME         TEXT NOT NULL,
   PRIMARY KEY ( TALK_NAME, LOCATION, ENCLOSURE_NAME, CANCELLATION_DATE, TALK_TIME )
);
"""


@pytest.fixture
def cancellation_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( CANCELLATION_PROVIDER_SCHEMA )

   yield conn

   conn.close()


def _cancellation_input(
      *,
      cancellation_date: str = CANCELLATION_DATE,
      talk_time: str = TALK_TIME,
      enclosure_name: str | None = None ) -> GuardiansTalkCancellationInput:
   return GuardiansTalkCancellationInput(
      talk_name=TALK_NAME,
      location=LOCATION,
      cancellation_date=cancellation_date,
      talk_time=talk_time,
      enclosure_name=enclosure_name )


def _insert_cancellation(
      conn: sqlite3.Connection,
      *,
      cancellation_date: str = CANCELLATION_DATE,
      talk_time: str = TALK_TIME,
      talk_name: str = TALK_NAME,
      location: str = LOCATION ) -> None:
   conn.execute(
      """   INSERT INTO GuardiansTalkCancellation (
               TALK_NAME, LOCATION, ENCLOSURE_NAME, CANCELLATION_DATE, TALK_TIME
            ) VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( talk_name, location, cancellation_date, talk_time ),
   )


def Test_FetchCancellationRecords_TestEmpty_ExpectEmptyList(
      cancellation_provider_conn: sqlite3.Connection ) -> None:
   cancellation_records = GuardiansTalkCancellationProvider.fetch_cancellation_records(
      cancellation_provider_conn,
      TALK_NAME,
      LOCATION,
      enclosure_name=None )

   assert cancellation_records == []


def Test_FetchCancellationRecords_TestMatchingTalk_ExpectMappedRecords(
      cancellation_provider_conn: sqlite3.Connection ) -> None:
   _insert_cancellation( cancellation_provider_conn )
   _insert_cancellation(
      cancellation_provider_conn,
      cancellation_date=OTHER_DATE,
      talk_time=SECOND_TALK_TIME )
   _insert_cancellation(
      cancellation_provider_conn,
      talk_name='Other Talk',
      location=LOCATION )
   cancellation_provider_conn.commit()

   records = GuardiansTalkCancellationProvider.fetch_cancellation_records(
      cancellation_provider_conn,
      TALK_NAME,
      LOCATION,
      enclosure_name=None )

   assert [
      ( record.cancellation_date, record.talk_time )
      for record in records
   ] == [
      ( CANCELLATION_DATE, TALK_TIME ),
      ( OTHER_DATE, SECOND_TALK_TIME ),
   ]


def Test_FetchCancellations_TestSavedRow_ExpectMappedInput(
      cancellation_provider_conn: sqlite3.Connection ) -> None:
   saved = _cancellation_input( enclosure_name=TestPlaces.enclosures.OUTDOOR )
   GuardiansTalkCancellationProvider.save_cancellation(
      cancellation_provider_conn,
      saved )

   cancellations = GuardiansTalkCancellationProvider.fetch_cancellations(
      cancellation_provider_conn )

   assert cancellations == [ saved ]


def Test_SaveCancellation_TestNewRow_ExpectTrueAndPersisted(
      cancellation_provider_conn: sqlite3.Connection ) -> None:
   cancellation = _cancellation_input()

   result = GuardiansTalkCancellationProvider.save_cancellation(
      cancellation_provider_conn,
      cancellation )

   assert result is True
   assert GuardiansTalkCancellationProvider.fetch_cancellations(
      cancellation_provider_conn ) == [ cancellation ]


def Test_SaveCancellation_TestDuplicate_ExpectFalse(
      cancellation_provider_conn: sqlite3.Connection ) -> None:
   GuardiansTalkCancellationProvider.save_cancellation(
      cancellation_provider_conn,
      _cancellation_input( enclosure_name=TestPlaces.enclosures.OUTDOOR ) )

   result = GuardiansTalkCancellationProvider.save_cancellation(
      cancellation_provider_conn,
      _cancellation_input( enclosure_name=TestPlaces.enclosures.OUTDOOR ) )

   assert result is False
