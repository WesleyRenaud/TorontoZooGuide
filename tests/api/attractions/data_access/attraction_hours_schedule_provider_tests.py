from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.attractions.data_access.attraction_hours_schedule_provider import AttractionHoursScheduleProvider
from api.attractions.data_access.attraction_hours_schedule_record import AttractionHoursScheduleRecord
from api.attractions.scheduling.attraction_hours_schedule import AttractionHoursSchedule
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
DATE_2026_07_31 = DateValues.date_key_string( date( 2026, 7, 31 ) )
DATE_2026_08_01 = DateValues.date_key_string( date( 2026, 8, 1 ) )
DATE_2026_08_31 = DateValues.date_key_string( date( 2026, 8, 31 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_15_00 = DateValues.time_key_string( time( 15, 0 ) )

ATTRACTION = TestPlaces.exhibits.KIDS_ZOO
OTHER_ATTRACTION = TestPlaces.attractions.SPLASH_ISLAND
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
WEEKDAY_START = DateValues.time_key_string( time( 10, 0 ) )
WEEKDAY_END = DateValues.time_key_string( time( 16, 0 ) )
WEEKEND_START = DateValues.time_key_string( time( 9, 0 ) )
WEEKEND_END = DateValues.time_key_string( time( 17, 0 ) )

ATTRACTION_HOURS_SCHEDULE_SCHEMA = """
CREATE TABLE AttractionHoursSchedule (
   ATTRACTION                      TEXT NOT NULL,
   SCHEDULE_START_DATE             TEXT NOT NULL,
   SCHEDULE_END_DATE               TEXT,
   WEEKDAY_START_TIME              TEXT NOT NULL,
   WEEKDAY_END_TIME                TEXT NOT NULL,
   WEEKEND_HOLIDAY_START_TIME      TEXT NOT NULL,
   WEEKEND_HOLIDAY_END_TIME        TEXT NOT NULL,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);
"""


def _hours_schedule(
      *,
      attraction: str = ATTRACTION,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      weekday_start_time: str = WEEKDAY_START,
      weekday_end_time: str = WEEKDAY_END,
      weekend_holiday_start_time: str = WEEKEND_START,
      weekend_holiday_end_time: str = WEEKEND_END ) -> AttractionHoursSchedule:
   return AttractionHoursSchedule(
      attraction=attraction,
      start_date=start_date,
      end_date=end_date,
      weekday_start_time=weekday_start_time,
      weekday_end_time=weekday_end_time,
      weekend_holiday_start_time=weekend_holiday_start_time,
      weekend_holiday_end_time=weekend_holiday_end_time )


def _hours_record(
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE ) -> AttractionHoursScheduleRecord:
   return AttractionHoursScheduleRecord(
      attraction=ATTRACTION,
      schedule_start_date=start_date,
      schedule_end_date=end_date,
      weekday_start_time=WEEKDAY_START,
      weekday_end_time=WEEKDAY_END,
      weekend_holiday_start_time=WEEKEND_START,
      weekend_holiday_end_time=WEEKEND_END )


def _fetch_hours_row(
      conn: sqlite3.Connection,
      start_date: str,
      attraction: str = ATTRACTION ) -> sqlite3.Row | None:
   return conn.execute(
      """   SELECT
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            FROM AttractionHoursSchedule
            WHERE ATTRACTION = ?
               AND SCHEDULE_START_DATE = ?;
      """,
      ( attraction, start_date ) ).fetchone()


@pytest.fixture
def attraction_hours_schedule_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ATTRACTION_HOURS_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def Test_SaveHoursSchedule_TestNewSchedule_ExpectPersistsRow(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   result = AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   assert result is True

   row = _fetch_hours_row( attraction_hours_schedule_conn, START_DATE )

   assert tuple( row ) == (
      ATTRACTION,
      START_DATE,
      END_DATE,
      WEEKDAY_START,
      WEEKDAY_END,
      WEEKEND_START,
      WEEKEND_END,
   )


def Test_SaveHoursSchedule_TestSameStartDate_ExpectUpdatesRow(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   result = AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule(
         end_date=DATE_2026_07_15,
         weekday_start_time=TIME_11_00,
         weekday_end_time=TIME_15_00,
         weekend_holiday_start_time=WEEKDAY_START,
         weekend_holiday_end_time=WEEKDAY_END ) )

   assert result is True

   row = _fetch_hours_row( attraction_hours_schedule_conn, START_DATE )

   assert tuple( row ) == (
      ATTRACTION,
      START_DATE,
      DATE_2026_07_15,
      TIME_11_00,
      TIME_15_00,
      WEEKDAY_START,
      WEEKDAY_END,
   )


def Test_SaveHoursSchedule_TestOverlappingDates_ExpectReturnsFalse(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   result = AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule(
         start_date=DATE_2026_06_15,
         end_date=DATE_2026_07_15 ) )

   assert result is False

   assert _fetch_hours_row( attraction_hours_schedule_conn, DATE_2026_06_15 ) is None


def Test_FetchHoursScheduleConflicts_TestOverlappingSchedule_ExpectConflictRecord(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   conflicts = AttractionHoursScheduleProvider.fetch_hours_schedule_conflicts(
      attraction_hours_schedule_conn,
      _hours_schedule(
         start_date=DATE_2026_06_15,
         end_date=DATE_2026_07_15 ) )

   assert len( conflicts ) == 1
   assert conflicts[ Position.FIRST ].attraction == ATTRACTION
   assert conflicts[ Position.FIRST ].schedule_start_date == START_DATE
   assert conflicts[ Position.FIRST ].schedule_end_date == END_DATE
   assert conflicts[ Position.FIRST ].weekday_start_time == WEEKDAY_START
   assert conflicts[ Position.FIRST ].weekend_holiday_end_time == WEEKEND_END


def Test_FetchHoursScheduleConflicts_TestNonOverlappingSchedule_ExpectEmpty(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   conflicts = AttractionHoursScheduleProvider.fetch_hours_schedule_conflicts(
      attraction_hours_schedule_conn,
      _hours_schedule(
         start_date=DATE_2026_07_01,
         end_date=DATE_2026_07_31 ) )

   assert conflicts == []


def Test_FetchHoursScheduleRecords_TestMultipleSchedules_ExpectOrderedRecords(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule(
         attraction=OTHER_ATTRACTION,
         start_date=DATE_2026_07_01,
         end_date=DATE_2026_07_31 ) )
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   records = AttractionHoursScheduleProvider.fetch_hours_schedule_records(
      attraction_hours_schedule_conn )

   assert len( records ) == 2
   assert records[ Position.FIRST ].attraction == ATTRACTION
   assert records[ Position.FIRST ].schedule_start_date == START_DATE
   assert records[ Position.SECOND ].attraction == OTHER_ATTRACTION
   assert records[ Position.SECOND ].schedule_start_date == DATE_2026_07_01


def Test_DeleteHoursSchedule_TestExistingSchedule_ExpectRemovesRow(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   AttractionHoursScheduleProvider.delete_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_record() )

   assert _fetch_hours_row( attraction_hours_schedule_conn, START_DATE ) is None


def Test_UpdateHoursScheduleDates_TestExistingSchedule_ExpectUpdatesDates(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   AttractionHoursScheduleProvider.update_hours_schedule_dates(
      attraction_hours_schedule_conn,
      _hours_record(),
      DATE_2026_07_01,
      DATE_2026_07_31 )

   assert _fetch_hours_row( attraction_hours_schedule_conn, START_DATE ) is None

   row = _fetch_hours_row( attraction_hours_schedule_conn, DATE_2026_07_01 )

   assert row is not None
   assert row[ 'SCHEDULE_START_DATE' ] == DATE_2026_07_01
   assert row[ 'SCHEDULE_END_DATE' ] == DATE_2026_07_31
   assert row[ 'WEEKDAY_START_TIME' ] == WEEKDAY_START


def Test_InsertCopiedHoursSchedule_TestExistingSchedule_ExpectInsertsCopy(
      attraction_hours_schedule_conn: sqlite3.Connection ) -> None:
   AttractionHoursScheduleProvider.save_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_schedule() )

   AttractionHoursScheduleProvider.insert_copied_hours_schedule(
      attraction_hours_schedule_conn,
      _hours_record(),
      DATE_2026_08_01,
      DATE_2026_08_31 )

   row = _fetch_hours_row( attraction_hours_schedule_conn, DATE_2026_08_01 )

   assert tuple( row ) == (
      ATTRACTION,
      DATE_2026_08_01,
      DATE_2026_08_31,
      WEEKDAY_START,
      WEEKDAY_END,
      WEEKEND_START,
      WEEKEND_END,
   )
   assert _fetch_hours_row( attraction_hours_schedule_conn, START_DATE ) is not None
