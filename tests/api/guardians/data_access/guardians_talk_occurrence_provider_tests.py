from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.guardians.data_access.guardians_talk_occurrence_provider import GuardiansTalkOccurrenceProvider
from api.guardians.occurrences.guardians_talk_occurrence_input import GuardiansTalkOccurrenceInput
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_06_10 = DateValues.date_key_string( date( 2026, 6, 10 ) )
DATE_2026_06_20 = DateValues.date_key_string( date( 2026, 6, 20 ) )

TALK_NAME = TestPlaces.animals.AFRICAN_LION
LOCATION = TestPlaces.exhibits.AFRICA_SAVANNA
X_COORD = 1.5
Y_COORD = 2.5
MAXIMUM_DURATION = 20
TALK_TIME = DateValues.display_time_string( time( 11, 0 ) )
SECOND_TALK_TIME = DateValues.display_time_string( time( 14, 0 ) )
OCCURRENCE_DATE = DateValues.date_key_string( date( 2026, 6, 15 ) )  # Monday
WEEKEND_DATE = DateValues.date_key_string( date( 2026, 6, 13 ) )  # Saturday
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )

OCCURRENCE_PROVIDER_SCHEMA = """
PRAGMA foreign_keys=OFF;

CREATE TABLE MeetTheGuardiansTalk (
   NAME             TEXT    NOT NULL,
   LOCATION         TEXT    NOT NULL,
   X_COORD          FLOAT   NOT NULL,
   Y_COORD          FLOAT   NOT NULL,
   MAXIMUM_DURATION INTEGER NOT NULL,
   ENCLOSURE_NAME   TEXT,
   PRIMARY KEY ( NAME, LOCATION, ENCLOSURE_NAME )
);

CREATE TABLE GuardiansTalkSchedule (
   TALK_NAME           TEXT NOT NULL,
   LOCATION            TEXT NOT NULL,
   ENCLOSURE_NAME      TEXT,
   SCHEDULE_START_DATE DATE NOT NULL,
   SCHEDULE_END_DATE   DATE,
   MONDAY              BOOL NOT NULL DEFAULT 0,
   TUESDAY             BOOL NOT NULL DEFAULT 0,
   WEDNESDAY           BOOL NOT NULL DEFAULT 0,
   THURSDAY            BOOL NOT NULL DEFAULT 0,
   FRIDAY              BOOL NOT NULL DEFAULT 0,
   SATURDAY            BOOL NOT NULL DEFAULT 0,
   SUNDAY              BOOL NOT NULL DEFAULT 0,
   TALK_TIME           TEXT NOT NULL,
   SCHEDULE_MESSAGE    TEXT,
   PRIMARY KEY ( TALK_NAME, LOCATION, ENCLOSURE_NAME, TALK_TIME, SCHEDULE_START_DATE )
);

CREATE TABLE GuardiansTalkOccurrence (
   TALK_NAME        TEXT NOT NULL,
   LOCATION         TEXT NOT NULL,
   ENCLOSURE_NAME   TEXT,
   OCCURRENCE_DATE  DATE NOT NULL,
   TALK_TIME        TEXT NOT NULL,
   PRIMARY KEY ( TALK_NAME, LOCATION, ENCLOSURE_NAME, OCCURRENCE_DATE, TALK_TIME )
);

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
def occurrence_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( OCCURRENCE_PROVIDER_SCHEMA )
   conn.execute(
      """   INSERT INTO MeetTheGuardiansTalk (
               NAME, LOCATION, ENCLOSURE_NAME, X_COORD, Y_COORD, MAXIMUM_DURATION
            ) VALUES ( ?, ?, NULL, ?, ?, ? );
      """,
      ( TALK_NAME, LOCATION, X_COORD, Y_COORD, MAXIMUM_DURATION ),
   )
   conn.commit()

   yield conn

   conn.close()


def _occurrence_input(
      *,
      occurrence_date: str = OCCURRENCE_DATE,
      talk_time: str = TALK_TIME,
      enclosure_name: str | None = None ) -> GuardiansTalkOccurrenceInput:
   return GuardiansTalkOccurrenceInput(
      talk_name=TALK_NAME,
      location=LOCATION,
      occurrence_date=occurrence_date,
      talk_time=talk_time,
      enclosure_name=enclosure_name )


def _insert_occurrence(
      conn: sqlite3.Connection,
      *,
      occurrence_date: str = OCCURRENCE_DATE,
      talk_time: str = TALK_TIME ) -> None:
   conn.execute(
      """   INSERT INTO GuardiansTalkOccurrence (
               TALK_NAME, LOCATION, ENCLOSURE_NAME, OCCURRENCE_DATE, TALK_TIME
            ) VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TALK_NAME, LOCATION, occurrence_date, talk_time ),
   )


def _insert_schedule(
      conn: sqlite3.Connection,
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      talk_time: str = TALK_TIME,
      monday: int = 1,
      tuesday: int = 1,
      wednesday: int = 1,
      thursday: int = 1,
      friday: int = 1,
      saturday: int = 0,
      sunday: int = 0 ) -> None:
   conn.execute(
      """   INSERT INTO GuardiansTalkSchedule (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               MONDAY,
               TUESDAY,
               WEDNESDAY,
               THURSDAY,
               FRIDAY,
               SATURDAY,
               SUNDAY,
               TALK_TIME,
               SCHEDULE_MESSAGE
            ) VALUES ( ?, ?, NULL, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         TALK_NAME,
         LOCATION,
         start_date,
         end_date,
         monday,
         tuesday,
         wednesday,
         thursday,
         friday,
         saturday,
         sunday,
         talk_time,
         None,
      ),
   )


def Test_OccurrenceRecordExists_TestMissing_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkOccurrenceProvider.occurrence_record_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is False


def Test_OccurrenceRecordExists_TestPersisted_ExpectTrue(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_occurrence( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   result = GuardiansTalkOccurrenceProvider.occurrence_record_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is True


def Test_OccurrenceExists_TestExplicitRecord_ExpectTrue(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_occurrence( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is True


def Test_OccurrenceExists_TestNoneDate_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      None,  # type: ignore[arg-type]
      TALK_TIME,
      enclosure_name=None )

   assert result is False


def Test_OccurrenceExists_TestScheduleOutsideDateRange_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      DateValues.date_key_string( date( 2026, 7, 15 ) ),
      TALK_TIME,
      enclosure_name=None )

   assert result is False


def Test_OccurrenceExists_TestScheduleCoversWeekday_ExpectTrue(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is True


def Test_OccurrenceExists_TestScheduleExcludesWeekday_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_schedule( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      WEEKEND_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is False


def Test_OccurrenceExists_TestNoMatchingSchedule_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkOccurrenceProvider.occurrence_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is False


def Test_SaveOccurrence_TestNewRow_ExpectTrueAndPersisted(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   result = GuardiansTalkOccurrenceProvider.save_occurrence(
      occurrence_provider_conn,
      _occurrence_input() )

   assert result is True

   result = GuardiansTalkOccurrenceProvider.occurrence_record_exists(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      OCCURRENCE_DATE,
      TALK_TIME,
      enclosure_name=None )

   assert result is True


def Test_SaveOccurrence_TestDuplicate_ExpectFalse(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   GuardiansTalkOccurrenceProvider.save_occurrence(
      occurrence_provider_conn,
      _occurrence_input( enclosure_name=TestPlaces.enclosures.OUTDOOR ) )

   result = GuardiansTalkOccurrenceProvider.save_occurrence(
      occurrence_provider_conn,
      _occurrence_input( enclosure_name=TestPlaces.enclosures.OUTDOOR ) )

   assert result is False


def Test_FetchOccurrenceRecords_TestEmptyRange_ExpectEmptyList(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   occurrence_records = GuardiansTalkOccurrenceProvider.fetch_occurrence_records(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      start_date=START_DATE,
      end_date=END_DATE,
      enclosure_name=None )

   assert occurrence_records == []


def Test_FetchOccurrenceRecords_TestDateRange_ExpectOrderedMatchingRows(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_occurrence(
      occurrence_provider_conn,
      occurrence_date=DATE_2026_06_10,
      talk_time=SECOND_TALK_TIME )
   _insert_occurrence(
      occurrence_provider_conn,
      occurrence_date=DATE_2026_06_10,
      talk_time=TALK_TIME )
   _insert_occurrence(
      occurrence_provider_conn,
      occurrence_date=DATE_2026_06_20,
      talk_time=TALK_TIME )
   _insert_occurrence(
      occurrence_provider_conn,
      occurrence_date=DateValues.date_key_string( date( 2026, 7, 1 ) ),
      talk_time=TALK_TIME )
   occurrence_provider_conn.commit()

   records = GuardiansTalkOccurrenceProvider.fetch_occurrence_records(
      occurrence_provider_conn,
      TALK_NAME,
      LOCATION,
      start_date=DATE_2026_06_10,
      end_date=DATE_2026_06_20,
      enclosure_name=None )

   assert [
      ( record.occurrence_date, record.talk_time )
      for record in records
   ] == [
      ( DATE_2026_06_10, TALK_TIME ),
      ( DATE_2026_06_10, SECOND_TALK_TIME ),
      ( DATE_2026_06_20, TALK_TIME ),
   ]


def Test_FetchDayScheduleRecordsFromOccurrences_TestEmpty_ExpectEmptyList(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   day_schedule_records_from_occurrences = GuardiansTalkOccurrenceProvider.fetch_day_schedule_records_from_occurrences(
      occurrence_provider_conn,
      OCCURRENCE_DATE )

   assert day_schedule_records_from_occurrences == []


def Test_FetchDayScheduleRecordsFromOccurrences_TestActiveOccurrence_ExpectMappedTalk(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_occurrence( occurrence_provider_conn )
   occurrence_provider_conn.commit()

   records = GuardiansTalkOccurrenceProvider.fetch_day_schedule_records_from_occurrences(
      occurrence_provider_conn,
      OCCURRENCE_DATE )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.name == TALK_NAME
   assert record.location == LOCATION
   assert record.x_coord == X_COORD
   assert record.y_coord == Y_COORD
   assert record.maximum_duration == MAXIMUM_DURATION
   assert record.talk_time == TALK_TIME


def Test_FetchDayScheduleRecordsFromOccurrences_TestCancelled_ExpectExcluded(
      occurrence_provider_conn: sqlite3.Connection ) -> None:
   _insert_occurrence( occurrence_provider_conn )
   occurrence_provider_conn.execute(
      """   INSERT INTO GuardiansTalkCancellation (
               TALK_NAME, LOCATION, ENCLOSURE_NAME, CANCELLATION_DATE, TALK_TIME
            ) VALUES ( ?, ?, NULL, ?, ? );
      """,
      ( TALK_NAME, LOCATION, OCCURRENCE_DATE, TALK_TIME ),
   )
   occurrence_provider_conn.commit()

   day_schedule_records_from_occurrences = GuardiansTalkOccurrenceProvider.fetch_day_schedule_records_from_occurrences(
      occurrence_provider_conn,
      OCCURRENCE_DATE )

   assert day_schedule_records_from_occurrences == []
