from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restaurants.data_access.restaurant_schedule_provider import RestaurantScheduleProvider
from api.restaurants.data_access.restaurant_schedule_record import RestaurantScheduleRecord
from api.restaurants.scheduling.restaurant_opening_schedule import RestaurantOpeningSchedule
from api.restaurants.scheduling.restaurant_schedule_override import RestaurantScheduleOverride
from api.shared.date_values import DateValues
from api.shared.enums.position import Position

DATE_2026_06_14 = DateValues.date_key_string( date( 2026, 6, 14 ) )
DATE_2026_06_15 = DateValues.date_key_string( date( 2026, 6, 15 ) )
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_15 = DateValues.date_key_string( date( 2026, 7, 15 ) )
DATE_2026_07_31 = DateValues.date_key_string( date( 2026, 7, 31 ) )
DATE_2026_08_01 = DateValues.date_key_string( date( 2026, 8, 1 ) )
DATE_2026_08_31 = DateValues.date_key_string( date( 2026, 8, 31 ) )
SPECIAL_OPEN_DAY = 'Special open day.'
UPDATED_PATIO_HOURS = 'Updated patio hours.'

RESTAURANT = 'Simba Safari Lodge'
START_DATE = DateValues.date_key_string( date( 2026, 6, 1 ) )
END_DATE = DateValues.date_key_string( date( 2026, 6, 30 ) )
MESSAGE = 'Summer patio hours.'
OVERRIDE_START = DateValues.date_key_string( date( 2026, 6, 10 ) )
OVERRIDE_END = DateValues.date_key_string( date( 2026, 6, 12 ) )
OVERRIDE_MESSAGE = 'Closed for private event.'

RESTAURANT_SCHEDULE_SCHEMA = """
CREATE TABLE RestaurantOpeningSchedule (
   RESTAURANT            TEXT NOT NULL,
   SCHEDULE_START_DATE   TEXT NOT NULL,
   SCHEDULE_END_DATE     TEXT,
   MONDAY                INTEGER NOT NULL DEFAULT 0,
   TUESDAY               INTEGER NOT NULL DEFAULT 0,
   WEDNESDAY             INTEGER NOT NULL DEFAULT 0,
   THURSDAY              INTEGER NOT NULL DEFAULT 0,
   FRIDAY                INTEGER NOT NULL DEFAULT 0,
   SATURDAY              INTEGER NOT NULL DEFAULT 0,
   SUNDAY                INTEGER NOT NULL DEFAULT 0,
   HOLIDAYS_ONLY         INTEGER NOT NULL DEFAULT 0,
   SCHEDULE_MESSAGE      TEXT,
   PRIMARY KEY ( RESTAURANT, SCHEDULE_START_DATE )
);

CREATE TABLE RestaurantScheduleOverride (
   RESTAURANT            TEXT NOT NULL,
   OVERRIDE_START_DATE   TEXT NOT NULL,
   OVERRIDE_END_DATE     TEXT,
   IS_CLOSED             INTEGER NOT NULL DEFAULT 1,
   OVERRIDE_MESSAGE      TEXT,
   PRIMARY KEY ( RESTAURANT, OVERRIDE_START_DATE )
);
"""


def _opening_schedule(
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE,
      monday: bool = True,
      tuesday: bool = True,
      wednesday: bool = True,
      thursday: bool = True,
      friday: bool = True,
      saturday: bool = False,
      sunday: bool = False,
      holidays_only: bool = False,
      message: str | None = MESSAGE ) -> RestaurantOpeningSchedule:
   return RestaurantOpeningSchedule(
      restaurant=RESTAURANT,
      start_date=start_date,
      end_date=end_date,
      monday=monday,
      tuesday=tuesday,
      wednesday=wednesday,
      thursday=thursday,
      friday=friday,
      saturday=saturday,
      sunday=sunday,
      holidays_only=holidays_only,
      message=message )


def _schedule_record(
      *,
      start_date: str = START_DATE,
      end_date: str | None = END_DATE ) -> RestaurantScheduleRecord:
   return RestaurantScheduleRecord(
      restaurant=RESTAURANT,
      schedule_start_date=start_date,
      schedule_end_date=end_date,
      monday=True,
      tuesday=True,
      wednesday=True,
      thursday=True,
      friday=True,
      saturday=False,
      sunday=False,
      holidays_only=False,
      schedule_message=MESSAGE )


def _fetch_opening_row(
      conn: sqlite3.Connection,
      start_date: str ) -> sqlite3.Row | None:
   return conn.execute(
      """   SELECT
               RESTAURANT,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               MONDAY,
               TUESDAY,
               WEDNESDAY,
               THURSDAY,
               FRIDAY,
               SATURDAY,
               SUNDAY,
               HOLIDAYS_ONLY,
               SCHEDULE_MESSAGE
            FROM RestaurantOpeningSchedule
            WHERE RESTAURANT = ?
               AND SCHEDULE_START_DATE = ?;
      """,
      ( RESTAURANT, start_date ) ).fetchone()


@pytest.fixture
def restaurant_schedule_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTAURANT_SCHEDULE_SCHEMA )

   yield conn

   conn.close()


def Test_SaveOpeningSchedule_TestNewSchedule_ExpectPersistsRow(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   result = RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   assert result is True

   row = _fetch_opening_row( restaurant_schedule_conn, START_DATE )

   assert tuple( row ) == (
      RESTAURANT,
      START_DATE,
      END_DATE,
      1,
      1,
      1,
      1,
      1,
      0,
      0,
      0,
      MESSAGE,
   )


def Test_SaveOpeningSchedule_TestSameStartDate_ExpectUpdatesRow(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   result = RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule(
         end_date=DATE_2026_07_15,
         saturday=True,
         sunday=True,
         message=UPDATED_PATIO_HOURS ) )

   assert result is True

   row = _fetch_opening_row( restaurant_schedule_conn, START_DATE )

   assert tuple( row ) == (
      RESTAURANT,
      START_DATE,
      DATE_2026_07_15,
      1,
      1,
      1,
      1,
      1,
      1,
      1,
      0,
      UPDATED_PATIO_HOURS,
   )


def Test_SaveOpeningSchedule_TestOverlappingDates_ExpectReturnsFalse(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   result = RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule(
         start_date=DATE_2026_06_15,
         end_date=DATE_2026_07_15,
         message='Overlapping.' ) )

   assert result is False

   assert _fetch_opening_row( restaurant_schedule_conn, DATE_2026_06_15 ) is None


def Test_FetchOpeningScheduleConflicts_TestOverlappingSchedule_ExpectConflictRecord(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   conflicts = RestaurantScheduleProvider.fetch_opening_schedule_conflicts(
      restaurant_schedule_conn,
      _opening_schedule(
         start_date=DATE_2026_06_15,
         end_date=DATE_2026_07_15 ) )

   assert len( conflicts ) == 1
   assert conflicts[ Position.FIRST ].restaurant == RESTAURANT
   assert conflicts[ Position.FIRST ].schedule_start_date == START_DATE
   assert conflicts[ Position.FIRST ].schedule_end_date == END_DATE
   assert conflicts[ Position.FIRST ].schedule_message == MESSAGE


def Test_FetchOpeningScheduleConflicts_TestNonOverlappingSchedule_ExpectEmpty(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   conflicts = RestaurantScheduleProvider.fetch_opening_schedule_conflicts(
      restaurant_schedule_conn,
      _opening_schedule(
         start_date=DATE_2026_07_01,
         end_date=DATE_2026_07_31 ) )

   assert conflicts == []


def Test_DeleteOpeningSchedule_TestExistingSchedule_ExpectRemovesRow(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   RestaurantScheduleProvider.delete_opening_schedule(
      restaurant_schedule_conn,
      _schedule_record() )

   assert _fetch_opening_row( restaurant_schedule_conn, START_DATE ) is None


def Test_UpdateOpeningScheduleDates_TestExistingSchedule_ExpectUpdatesDates(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   RestaurantScheduleProvider.update_opening_schedule_dates(
      restaurant_schedule_conn,
      _schedule_record(),
      DATE_2026_07_01,
      DATE_2026_07_31 )

   assert _fetch_opening_row( restaurant_schedule_conn, START_DATE ) is None

   row = _fetch_opening_row( restaurant_schedule_conn, DATE_2026_07_01 )

   assert row is not None
   assert row[ 'SCHEDULE_START_DATE' ] == DATE_2026_07_01
   assert row[ 'SCHEDULE_END_DATE' ] == DATE_2026_07_31
   assert row[ 'SCHEDULE_MESSAGE' ] == MESSAGE


def Test_InsertCopiedOpeningSchedule_TestExistingSchedule_ExpectInsertsCopy(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_opening_schedule(
      restaurant_schedule_conn,
      _opening_schedule() )

   RestaurantScheduleProvider.insert_copied_opening_schedule(
      restaurant_schedule_conn,
      _schedule_record(),
      DATE_2026_08_01,
      DATE_2026_08_31 )

   row = _fetch_opening_row( restaurant_schedule_conn, DATE_2026_08_01 )

   assert tuple( row ) == (
      RESTAURANT,
      DATE_2026_08_01,
      DATE_2026_08_31,
      1,
      1,
      1,
      1,
      1,
      0,
      0,
      0,
      MESSAGE,
   )
   assert _fetch_opening_row( restaurant_schedule_conn, START_DATE ) is not None


def Test_SaveScheduleOverride_TestNewOverride_ExpectPersistsRow(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   override = RestaurantScheduleOverride(
      restaurant=RESTAURANT,
      start_date=OVERRIDE_START,
      end_date=OVERRIDE_END,
      is_closed=True,
      message=OVERRIDE_MESSAGE )

   result = RestaurantScheduleProvider.save_schedule_override(
      restaurant_schedule_conn,
      override )

   assert result is True

   row = restaurant_schedule_conn.execute(
      """   SELECT
               RESTAURANT,
               OVERRIDE_START_DATE,
               OVERRIDE_END_DATE,
               IS_CLOSED,
               OVERRIDE_MESSAGE
            FROM RestaurantScheduleOverride
            WHERE RESTAURANT = ?
               AND OVERRIDE_START_DATE = ?;
      """,
      ( RESTAURANT, OVERRIDE_START ) ).fetchone()

   assert tuple( row ) == (
      RESTAURANT,
      OVERRIDE_START,
      OVERRIDE_END,
      1,
      OVERRIDE_MESSAGE,
   )


def Test_SaveScheduleOverride_TestExistingOverride_ExpectUpdatesRow(
      restaurant_schedule_conn: sqlite3.Connection ) -> None:
   RestaurantScheduleProvider.save_schedule_override(
      restaurant_schedule_conn,
      RestaurantScheduleOverride(
         restaurant=RESTAURANT,
         start_date=OVERRIDE_START,
         end_date=OVERRIDE_END,
         is_closed=True,
         message=OVERRIDE_MESSAGE ) )

   result = RestaurantScheduleProvider.save_schedule_override(
      restaurant_schedule_conn,
      RestaurantScheduleOverride(
         restaurant=RESTAURANT,
         start_date=OVERRIDE_START,
         end_date=DATE_2026_06_14,
         is_closed=False,
         message=SPECIAL_OPEN_DAY ) )

   assert result is True

   row = restaurant_schedule_conn.execute(
      """   SELECT OVERRIDE_END_DATE, IS_CLOSED, OVERRIDE_MESSAGE
            FROM RestaurantScheduleOverride
            WHERE RESTAURANT = ?
               AND OVERRIDE_START_DATE = ?;
      """,
      ( RESTAURANT, OVERRIDE_START ) ).fetchone()

   assert tuple( row ) == ( DATE_2026_06_14, 0, SPECIAL_OPEN_DAY )
