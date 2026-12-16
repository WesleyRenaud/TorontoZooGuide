from __future__ import annotations

from datetime import date
from datetime import time
import sqlite3

from api_test_support.test_places import TestPlaces
import pytest

from api.attractions.data_access.attraction_provider import AttractionProvider
from api.attractions.domain.attraction_info_link import AttractionInfoLink
from api.shared.date_values import DateValues
from api.shared.enums.position import Position
from api.shared.enums.transportation_name import TransportationName
from api.shared.peak_months import PeakMonths

CLOSED_FOR_MAINTENANCE = 'Closed for maintenance'
DATE_2026_05_01 = DateValues.date_key_string( date( 2026, 5, 1 ) )
DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_07_01 = DateValues.date_key_string( date( 2026, 7, 1 ) )
DATE_2026_07_07 = DateValues.date_key_string( date( 2026, 7, 7 ) )
DATE_2026_09_30 = DateValues.date_key_string( date( 2026, 9, 30 ) )
LEARN_MORE = 'Learn more'
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_10_00 = DateValues.time_key_string( time( 10, 0 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_16_00 = DateValues.time_key_string( time( 16, 0 ) )
TIME_17_00 = DateValues.time_key_string( time( 17, 0 ) )
TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK
WEEKDAYS_ONLY = 'Weekdays only'

ATTRACTION_PROVIDER_SCHEMA = """
CREATE TABLE Attraction (
   NAME                     TEXT    NOT NULL PRIMARY KEY,
   FREE_WITH_ADMISSION      INTEGER NOT NULL,
   DESCRIPTION              TEXT    NOT NULL,
   INFO_LINK                TEXT    NOT NULL,
   HYPERLINK_TEXT           TEXT    NOT NULL,
   X_COORD                  REAL    NOT NULL,
   Y_COORD                  REAL    NOT NULL,
   REGION                   TEXT    NOT NULL,
   IS_ALSO_TRANSPORTATION   INTEGER NOT NULL,
   WEEKDAY_START_MONTH      INTEGER,
   WEEKDAY_END_MONTH        INTEGER,
   WEEKEND_START_MONTH      INTEGER,
   WEEKEND_END_MONTH        INTEGER
);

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

CREATE TABLE AttractionOpeningSchedule (
   ATTRACTION            TEXT    NOT NULL,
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
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);

CREATE TABLE AttractionScheduleOverride (
   ATTRACTION            TEXT    NOT NULL,
   OVERRIDE_START_DATE   TEXT    NOT NULL,
   OVERRIDE_END_DATE     TEXT,
   IS_CLOSED             INTEGER NOT NULL DEFAULT 1,
   OVERRIDE_MESSAGE      TEXT,
   PRIMARY KEY ( ATTRACTION, OVERRIDE_START_DATE )
);
"""

CAROUSEL = TestPlaces.attractions.CONSERVATION_CAROUSEL
VISIT_DATE = date( 2026, 6, 15 )
OTHER_DAY = date( 2026, 12, 25 )


@pytest.fixture
def attraction_provider_conn() -> sqlite3.Connection:
   conn = sqlite3.connect( ':memory:' )
   conn.row_factory = sqlite3.Row
   conn.executescript( ATTRACTION_PROVIDER_SCHEMA )

   yield conn

   conn.close()


def _insert_attraction(
      conn: sqlite3.Connection,
      *,
      name: str,
      free_with_admission: int = 1,
      is_also_transportation: int = 0,
      months: PeakMonths = PeakMonths() ) -> None:
   conn.execute(
      """   INSERT INTO Attraction (
               NAME,
               FREE_WITH_ADMISSION,
               DESCRIPTION,
               INFO_LINK,
               HYPERLINK_TEXT,
               X_COORD,
               Y_COORD,
               REGION,
               IS_ALSO_TRANSPORTATION,
               WEEKDAY_START_MONTH,
               WEEKDAY_END_MONTH,
               WEEKEND_START_MONTH,
               WEEKEND_END_MONTH
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         name,
         free_with_admission,
         f'{ name } description',
         f'https://example.test/{ name }',
         LEARN_MORE,
         10.5,
         20.5,
         TUNDRA_TREK,
         is_also_transportation,
         months.weekday_start,
         months.weekday_end,
         months.weekend_start,
         months.weekend_end,
      ),
   )


def Test_FetchAttractionNames_TestEmpty_ExpectEmptyList(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_names = AttractionProvider.fetch_attraction_names( attraction_provider_conn )

   assert attraction_names == []


def Test_FetchAttractionNames_TestPopulated_ExpectNames(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   _insert_attraction( attraction_provider_conn, name=CAROUSEL )
   _insert_attraction(
      attraction_provider_conn,
      name=TransportationName.ZOOMOBILE,
      free_with_admission=0,
      is_also_transportation=1 )
   attraction_provider_conn.commit()

   names = AttractionProvider.fetch_attraction_names( attraction_provider_conn )

   assert set( names ) == { CAROUSEL, TransportationName.ZOOMOBILE }


def Test_FetchAttractionInfoLinks_TestMultipleAttractions_ExpectNameAndLinkOrdered(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   _insert_attraction( attraction_provider_conn, name=TransportationName.ZOOMOBILE )
   _insert_attraction( attraction_provider_conn, name=CAROUSEL )
   attraction_provider_conn.commit()

   links = AttractionProvider.fetch_attraction_info_links( attraction_provider_conn )

   assert links == [
      AttractionInfoLink(
         name=CAROUSEL,
         info_link=f'https://example.test/{ CAROUSEL }',
      ),
      AttractionInfoLink(
         name=TransportationName.ZOOMOBILE,
         info_link=f'https://example.test/{ TransportationName.ZOOMOBILE }',
      ),
   ]


def Test_FetchAttractionRecords_TestNoMonthsOrHours_ExpectOpenMonthsAndNullHours(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   _insert_attraction( attraction_provider_conn, name=CAROUSEL )
   attraction_provider_conn.commit()

   records = AttractionProvider.fetch_attraction_records(
      attraction_provider_conn,
      VISIT_DATE )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.name == CAROUSEL
   assert record.free_with_admission == 1
   assert record.description == f'{ CAROUSEL } description'
   assert record.info_link == f'https://example.test/{ CAROUSEL }'
   assert record.hyperlink_text == LEARN_MORE
   assert record.x_coord == 10.5
   assert record.y_coord == 20.5
   assert record.region == TUNDRA_TREK
   assert record.peak_months == PeakMonths()
   assert record.weekday_start_time is None
   assert record.weekday_end_time is None
   assert record.weekend_holiday_start_time is None
   assert record.weekend_holiday_end_time is None
   assert record.is_also_transportation is False


def Test_FetchAttractionRecords_TestMonthsAndHours_ExpectJoinedValues(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   months = PeakMonths( 4, 10, 3, 12 )
   _insert_attraction(
      attraction_provider_conn,
      name=TransportationName.ZOOMOBILE,
      free_with_admission=0,
      is_also_transportation=1,
      months=months )
   attraction_provider_conn.execute(
      """   INSERT INTO AttractionHoursSchedule (
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         TransportationName.ZOOMOBILE,
         DATE_2026_06_01,
         DateValues.date_key_string( date( 2026, 8, 31 ) ),
         TIME_10_00,
         TIME_16_00,
         TIME_09_30,
         TIME_17_00,
      ),
   )
   attraction_provider_conn.commit()

   records = AttractionProvider.fetch_attraction_records(
      attraction_provider_conn,
      VISIT_DATE )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.name == TransportationName.ZOOMOBILE
   assert record.free_with_admission == 0
   assert record.peak_months == months
   assert record.weekday_start_time == TIME_10_00
   assert record.weekday_end_time == TIME_16_00
   assert record.weekend_holiday_start_time == TIME_09_30
   assert record.weekend_holiday_end_time == TIME_17_00
   assert record.is_also_transportation is True


def Test_FetchAttractionRecords_TestHoursOutsideVisitDate_ExpectNullHours(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   _insert_attraction( attraction_provider_conn, name=CAROUSEL )
   attraction_provider_conn.execute(
      """   INSERT INTO AttractionHoursSchedule (
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            )
            VALUES ( ?, ?, ?, ?, ?, ?, ? );
      """,
      (
         CAROUSEL,
         DateValues.date_key_string( date( 2026, 1, 1 ) ),
         DateValues.date_key_string( date( 2026, 3, 31 ) ),
         TIME_10_00,
         DateValues.time_key_string( time( 15, 0 ) ),
         TIME_10_00,
         TIME_16_00,
      ),
   )
   attraction_provider_conn.commit()

   records = AttractionProvider.fetch_attraction_records(
      attraction_provider_conn,
      VISIT_DATE )

   assert len( records ) == 1
   assert records[ Position.FIRST ].weekday_start_time is None
   assert records[ Position.FIRST ].weekday_end_time is None


def Test_FetchAttractionRecordForCalendarDay_TestMissingAttraction_ExpectNone(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_record_for_calendar_day = AttractionProvider.fetch_attraction_record_for_calendar_day(
      attraction_provider_conn,
      CAROUSEL,
      VISIT_DATE )

   assert attraction_record_for_calendar_day is None


def Test_FetchAttractionRecordForCalendarDay_TestOpenEndedHours_ExpectJoinedHours(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   _insert_attraction( attraction_provider_conn, name=CAROUSEL )
   attraction_provider_conn.execute(
      """   INSERT INTO AttractionHoursSchedule (
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            )
            VALUES ( ?, ?, NULL, ?, ?, ?, ? );
      """,
      ( CAROUSEL, DATE_2026_06_01, TIME_11_00, TIME_17_00, TIME_10_00, DateValues.time_key_string( time( 18, 0 ) ) ),
   )
   attraction_provider_conn.commit()

   matching = AttractionProvider.fetch_attraction_record_for_calendar_day(
      attraction_provider_conn,
      CAROUSEL,
      VISIT_DATE )
   other_day = AttractionProvider.fetch_attraction_record_for_calendar_day(
      attraction_provider_conn,
      CAROUSEL,
      OTHER_DAY )

   assert matching is not None
   assert matching.weekday_start_time == TIME_11_00
   assert matching.peak_months == PeakMonths()
   assert other_day is not None
   assert other_day.peak_months == PeakMonths()
   assert other_day.weekday_start_time == TIME_11_00


def Test_FetchAttractionScheduleRecords_TestEmpty_ExpectEmptyList(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_schedule_records = AttractionProvider.fetch_attraction_schedule_records(
      attraction_provider_conn )

   assert attraction_schedule_records == []


def Test_FetchAttractionScheduleRecords_TestPopulated_ExpectMappedFields(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_provider_conn.execute(
      """   INSERT INTO AttractionOpeningSchedule (
               ATTRACTION,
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
            VALUES ( ?, ?, ?, 1, 1, 1, 1, 1, 0, 0, 0, ? );
      """,
      ( CAROUSEL, DATE_2026_05_01, DATE_2026_09_30, WEEKDAYS_ONLY ),
   )
   attraction_provider_conn.commit()

   records = AttractionProvider.fetch_attraction_schedule_records(
      attraction_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.attraction == CAROUSEL
   assert record.schedule_start_date == DATE_2026_05_01
   assert record.schedule_end_date == DATE_2026_09_30
   assert record.monday == 1
   assert record.saturday == 0
   assert record.holidays_only == 0
   assert record.schedule_message == WEEKDAYS_ONLY


def Test_FetchAttractionScheduleOverrideRecords_TestEmpty_ExpectEmptyList(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_schedule_override_records = AttractionProvider.fetch_attraction_schedule_override_records(
      attraction_provider_conn )

   assert attraction_schedule_override_records == []


def Test_FetchAttractionScheduleOverrideRecords_TestPopulated_ExpectMappedFields(
      attraction_provider_conn: sqlite3.Connection ) -> None:
   attraction_provider_conn.execute(
      """   INSERT INTO AttractionScheduleOverride (
               ATTRACTION,
               OVERRIDE_START_DATE,
               OVERRIDE_END_DATE,
               IS_CLOSED,
               OVERRIDE_MESSAGE
            )
            VALUES ( ?, ?, ?, 1, ? );
      """,
      ( CAROUSEL, DATE_2026_07_01, DATE_2026_07_07, CLOSED_FOR_MAINTENANCE ),
   )
   attraction_provider_conn.commit()

   records = AttractionProvider.fetch_attraction_schedule_override_records(
      attraction_provider_conn )

   assert len( records ) == 1
   record = records[ Position.FIRST ]
   assert record.attraction == CAROUSEL
   assert record.override_start_date == DATE_2026_07_01
   assert record.override_end_date == DATE_2026_07_07
   assert record.is_closed == 1
   assert record.override_message == CLOSED_FOR_MAINTENANCE
