from __future__ import annotations

from datetime import date
import sqlite3

import pytest

from api.restaurants.data_access.restaurant_provider import RestaurantProvider
from api.restaurants.domain.restaurant_menu_link import RestaurantMenuLink
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.peak_months import PeakMonths

DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_07_04 = DateValues.date_key_string( date( 2026, 7, 4 ) )
NEAR_ENTRANCE = 'Near Entrance'
SPECIAL_HOURS = 'Special hours'
WEEKENDS_AND_HOLIDAYS = 'Weekends and holidays'

RESTAURANT_PROVIDER_SCHEMA = """
CREATE TABLE Restaurant (
   NAME           TEXT NOT NULL PRIMARY KEY,
   LOCATION       TEXT,
   SUB_LOCATION   TEXT,
   DESCRIPTION    TEXT NOT NULL,
   MENU_LINK      TEXT,
   X_COORD        REAL NOT NULL,
   Y_COORD        REAL NOT NULL,
   WEEKDAY_START_MONTH      INTEGER,
   WEEKDAY_END_MONTH        INTEGER,
   WEEKEND_START_MONTH      INTEGER,
   WEEKEND_END_MONTH        INTEGER
);

CREATE TABLE RestaurantOpeningSchedule (
   RESTAURANT            TEXT    NOT NULL,
   SCHEDULE_START_DATE   TEXT    NOT NULL,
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
   RESTAURANT            TEXT    NOT NULL,
   OVERRIDE_START_DATE   TEXT    NOT NULL,
   OVERRIDE_END_DATE     TEXT,
   IS_CLOSED             INTEGER NOT NULL DEFAULT 1,
   OVERRIDE_MESSAGE      TEXT,
   PRIMARY KEY ( RESTAURANT, OVERRIDE_START_DATE )
);
"""

PEACOCK_CAFE = 'Peacock Cafe'
SIMBA_SNACKS = 'Simba Snacks'


@pytest.fixture
def restaurant_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( RESTAURANT_PROVIDER_SCHEMA )

   yield conn

   conn.close()


def _insert_restaurant(
      conn: sqlite3.Connection,
      *,
      name: str,
      location: str | None = 'Africa',
      sub_location: str | None = None,
      menu_link: str | None = None,
      months: PeakMonths = PeakMonths() ) -> None:
   conn.execute(
      """   INSERT INTO Restaurant (
               NAME,
               LOCATION,
               SUB_LOCATION,
               DESCRIPTION,
               MENU_LINK,
               X_COORD,
               Y_COORD,
               WEEKDAY_START_MONTH,
               WEEKDAY_END_MONTH,
               WEEKEND_START_MONTH,
               WEEKEND_END_MONTH
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         name,
         location,
         sub_location,
         f'{ name } description',
         menu_link,
         1.0,
         2.0,
         months.weekday_start,
         months.weekday_end,
         months.weekend_start,
         months.weekend_end,
      ),
   )


def Test_FetchRestaurantNames_TestEmpty_ExpectEmptyList(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   restaurant_names = RestaurantProvider.fetch_restaurant_names( restaurant_provider_conn )

   assert restaurant_names == []


def Test_FetchRestaurantNames_TestPopulated_ExpectNames(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   _insert_restaurant( restaurant_provider_conn, name=PEACOCK_CAFE )
   _insert_restaurant( restaurant_provider_conn, name=SIMBA_SNACKS )
   restaurant_provider_conn.commit()

   names = RestaurantProvider.fetch_restaurant_names( restaurant_provider_conn )

   assert set( names ) == { PEACOCK_CAFE, SIMBA_SNACKS }


def Test_FetchRestaurantMenuLinks_TestMultipleRestaurants_ExpectNameAndLinkOrdered(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   _insert_restaurant( restaurant_provider_conn, name=SIMBA_SNACKS, menu_link=None )
   _insert_restaurant(
      restaurant_provider_conn,
      name=PEACOCK_CAFE,
      menu_link='https://example.test/menu' )
   restaurant_provider_conn.commit()

   links = RestaurantProvider.fetch_restaurant_menu_links( restaurant_provider_conn )

   assert links == [
      RestaurantMenuLink( name=PEACOCK_CAFE, menu_link='https://example.test/menu' ),
      RestaurantMenuLink( name=SIMBA_SNACKS, menu_link='' ),
   ]


def Test_FetchRestaurantRecords_TestNoMonths_ExpectOpenMonths(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   _insert_restaurant(
      restaurant_provider_conn,
      name=PEACOCK_CAFE,
      sub_location=NEAR_ENTRANCE,
      menu_link='https://example.test/menu' )
   restaurant_provider_conn.commit()

   records = RestaurantProvider.fetch_restaurant_records( restaurant_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.name == PEACOCK_CAFE
   assert record.location == 'Africa'
   assert record.sub_location == NEAR_ENTRANCE
   assert record.description == f'{ PEACOCK_CAFE } description'
   assert record.menu_link == 'https://example.test/menu'
   assert record.x_coord == 1.0
   assert record.y_coord == 2.0
   assert record.peak_months == PeakMonths()


def Test_FetchRestaurantRecords_TestMonths_ExpectStoredMonths(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   months = PeakMonths( 4, 10, 3, 12 )
   _insert_restaurant(
      restaurant_provider_conn,
      name=SIMBA_SNACKS,
      months=months )
   restaurant_provider_conn.commit()

   records = RestaurantProvider.fetch_restaurant_records( restaurant_provider_conn )

   assert len( records ) == 1
   assert records[ Position.FIRST ].name == SIMBA_SNACKS
   assert records[ Position.FIRST ].peak_months == months


def Test_FetchRestaurantScheduleRecords_TestEmpty_ExpectEmptyList(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   restaurant_schedule_records = RestaurantProvider.fetch_restaurant_schedule_records(
      restaurant_provider_conn )

   assert restaurant_schedule_records == []


def Test_FetchRestaurantScheduleRecords_TestPopulated_ExpectMappedFields(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   restaurant_provider_conn.execute(
      """   INSERT INTO RestaurantOpeningSchedule (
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
            )
            VALUES ( ?, ?, NULL, 0, 0, 0, 0, 0, 1, 1, 1, ? );
      """,
      ( PEACOCK_CAFE, DATE_2026_06_01, WEEKENDS_AND_HOLIDAYS ),
   )
   restaurant_provider_conn.commit()

   records = RestaurantProvider.fetch_restaurant_schedule_records(
      restaurant_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.restaurant == PEACOCK_CAFE
   assert record.schedule_start_date == DATE_2026_06_01
   assert record.schedule_end_date is None
   assert record.saturday == 1
   assert record.sunday == 1
   assert record.monday == 0
   assert record.holidays_only == 1
   assert record.schedule_message == WEEKENDS_AND_HOLIDAYS


def Test_FetchRestaurantScheduleOverrideRecords_TestEmpty_ExpectEmptyList(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   restaurant_schedule_override_records = RestaurantProvider.fetch_restaurant_schedule_override_records(
      restaurant_provider_conn )

   assert restaurant_schedule_override_records == []


def Test_FetchRestaurantScheduleOverrideRecords_TestPopulated_ExpectMappedFields(
      restaurant_provider_conn: sqlite3.Connection ) -> None:
   restaurant_provider_conn.execute(
      """   INSERT INTO RestaurantScheduleOverride (
               RESTAURANT,
               OVERRIDE_START_DATE,
               OVERRIDE_END_DATE,
               IS_CLOSED,
               OVERRIDE_MESSAGE
            )
            VALUES ( ?, ?, ?, 0, ? );
      """,
      ( PEACOCK_CAFE, DATE_2026_07_04, DATE_2026_07_04, SPECIAL_HOURS ),
   )
   restaurant_provider_conn.commit()

   records = RestaurantProvider.fetch_restaurant_schedule_override_records(
      restaurant_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.restaurant == PEACOCK_CAFE
   assert record.override_start_date == DATE_2026_07_04
   assert record.override_end_date == DATE_2026_07_04
   assert record.is_closed == 0
   assert record.override_message == SPECIAL_HOURS
