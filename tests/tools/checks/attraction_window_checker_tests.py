from __future__ import annotations

from datetime import date
from datetime import time
from datetime import timedelta
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from tools.checks.attraction_hours_reader import AttractionHoursReader
from tools.checks.attraction_window_checker import AttractionWindowChecker as CHECKER
from tools.checks.check_report import CheckReport
from tools.checks.exhibit_region_colors import ExhibitRegionColors
from tools.checks.opening_window import OpeningWindow
from tools.checks.website_page import WebsitePage
from tools.checks.weekday_window import WeekdayWindow

CLOSED_FOR_THE_SEASON = 'Closed for the Season'
DATE_2026_01_01 = DateValues.date_key_string( date( 2026, 1, 1 ) )
DATE_2026_07_29 = DateValues.date_key_string( date( 2026, 7, 29 ) )
DATE_2026_11_16 = DateValues.date_key_string( date( 2026, 11, 16 ) )
DATE_2026_12_24 = DateValues.date_key_string( date( 2026, 12, 24 ) )
DATE_2026_12_26 = DateValues.date_key_string( date( 2026, 12, 26 ) )
DATE_2026_12_31 = DateValues.date_key_string( date( 2026, 12, 31 ) )
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU
OPEN_DAILY = 'Open Daily'
OPEN_WEEKENDS_HOLIDAYS = 'Open Weekends & Holidays'
SET_THE_ATTRACTION_HOURS = 'Set the attraction hours'
SPLASH = TestPlaces.attractions.SPLASH_ISLAND
STRONG_10_00AM_4_30PM_STRONG = '<strong>10:00am - 4:30pm</strong>'
STRONG_WEATHER_PERMITTING_STRONG = '<strong>Weather Permitting</strong>'
STRONG_WEEKDAYS_10_00AM_4_00PM_WEEKENDS_HOLIDAYS_1 = '<strong>Weekdays: 10:00am - 4:00pm Weekends/Holidays: 10:00am - 5:30pm</strong>'
TIME_09_00 = DateValues.time_key_string( time( 9, 0 ) )
TIME_10_00_AM = DateValues.display_time_string( time( 10, 0 ) )
TIME_11_00_AM = DateValues.display_time_string( time( 11, 0 ) )
TIME_19_00 = DateValues.time_key_string( time( 19, 0 ) )
TIME_4_00_PM = DateValues.display_time_string( time( 16, 0 ) )
TIME_4_30_PM = DateValues.display_time_string( time( 16, 30 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_5_30_PM = DateValues.display_time_string( time( 17, 30 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )

class WindowSchedule( NamedTuple ):
   name: str
   start: str
   end: str | None
   weekdays: list[ int ]
   holidays_only: int


class PageCard( NamedTuple ):
   href: str
   title: str
   status: str


class AttractionHours( NamedTuple ):
   name: str
   start: str
   end: str | None
   weekday_start: str
   weekday_end: str
   weekend_start: str
   weekend_end: str


class HoursOpening( NamedTuple ):
   name: str
   months: list[ int ]
   closed: int


class CheckResult( NamedTuple ):
   code: int
   output: str


ZOOM = TestPlaces.transportation.ZOOMMOBILE
TODAY = date( 2026, 11, 9 )
SCHEMA = """
CREATE TABLE Attraction (
   NAME                 TEXT NOT NULL PRIMARY KEY,
   INFO_LINK            TEXT NOT NULL,
   WEEKDAY_START_MONTH  INTEGER,
   WEEKDAY_END_MONTH    INTEGER,
   WEEKEND_START_MONTH  INTEGER,
   WEEKEND_END_MONTH    INTEGER
);

CREATE TABLE AttractionOpeningSchedule (
   ATTRACTION           TEXT NOT NULL,
   SCHEDULE_START_DATE  DATE NOT NULL,
   SCHEDULE_END_DATE    DATE,
   MONDAY               BOOL NOT NULL DEFAULT 0,
   TUESDAY              BOOL NOT NULL DEFAULT 0,
   WEDNESDAY            BOOL NOT NULL DEFAULT 0,
   THURSDAY             BOOL NOT NULL DEFAULT 0,
   FRIDAY               BOOL NOT NULL DEFAULT 0,
   SATURDAY             BOOL NOT NULL DEFAULT 0,
   SUNDAY               BOOL NOT NULL DEFAULT 0,
   HOLIDAYS_ONLY        BOOL NOT NULL DEFAULT 0,
   SCHEDULE_MESSAGE     TEXT,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);

CREATE TABLE AttractionHoursSchedule (
   ATTRACTION                      TEXT NOT NULL,
   SCHEDULE_START_DATE             DATE NOT NULL,
   SCHEDULE_END_DATE               DATE,
   WEEKDAY_START_TIME              VARCHAR(16) NOT NULL,
   WEEKDAY_END_TIME                VARCHAR(16) NOT NULL,
   WEEKEND_HOLIDAY_START_TIME      VARCHAR(16) NOT NULL,
   WEEKEND_HOLIDAY_END_TIME        VARCHAR(16) NOT NULL,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);
"""


def _write_database(
      path: Path,
      schedules: list[ WindowSchedule ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Attraction ( NAME, INFO_LINK ) VALUES ( ?, ? )',
      [
         ( ZOOM, 'https://www.torontozoo.com/tickets/zoomobile' ),
         ( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
      ],
   )

   for name, start, end, days, holidays in schedules:
      connection.execute(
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
                  HOLIDAYS_ONLY
               ) VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? )
         """,
         ( name, start, end, *days, holidays ),
      )

   connection.commit()
   connection.close()


def _page( cards: list[ PageCard ] ) -> str:
   return ''.join(
      f'<a class="col3" href="{ href }">'
      f'<div class="col3title">{ title }</div>'
      f'<span class="opentxt">{ status }</span>'
      '</a>'
      for href, title, status in cards
   )


def _install_page( monkeypatch: pytest.MonkeyPatch, page: str ) -> None:
   def fetch_text( url: str ) -> str:
      return page

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _rows( database: Path, name: str ) -> list[ sqlite3.Row ]:
   connection = sqlite3.connect( database )
   connection.row_factory = sqlite3.Row
   rows = connection.execute(
      """   SELECT *
            FROM AttractionOpeningSchedule
            WHERE ATTRACTION = ?
            ORDER BY SCHEDULE_START_DATE
      """,
      ( name, ),
   ).fetchall()
   connection.close()
   return rows


def _check(
      database: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   CheckReport.reset_fixed_count()
   result = CHECKER.check_schedules( database, TODAY )
   return CheckResult( result, capsys.readouterr().out )


HOURS_DAY = date( 2026, 9, 1 )
SEASON_END = DateValues.date_key_string( date( 2026, 10, 31 ) )
ZOOM = TestPlaces.transportation.ZOOMMOBILE
SPLASH = SPLASH
GREENHOUSE = 'Greenhouse'
DAILY = [ 1, 1, 1, 1, 1, 1, 1 ]
WEEKEND = [ 0, 0, 0, 0, 0, 1, 1 ]
HOURS_SCHEMA = """
CREATE TABLE ZooHours (
   OPERATING_DATE        DATE NOT NULL PRIMARY KEY,
   EARLY_ADMISSION_TIME  VARCHAR(5),
   OPEN_TIME             VARCHAR(5) NOT NULL,
   LAST_ADMISSION_TIME   VARCHAR(5) NOT NULL,
   CLOSE_TIME            VARCHAR(5) NOT NULL
);

CREATE TABLE Attraction (
   NAME                 TEXT NOT NULL PRIMARY KEY,
   INFO_LINK            TEXT NOT NULL,
   WEEKDAY_START_MONTH  INTEGER,
   WEEKDAY_END_MONTH    INTEGER,
   WEEKEND_START_MONTH  INTEGER,
   WEEKEND_END_MONTH    INTEGER
);

CREATE TABLE AttractionOpeningSchedule (
   ATTRACTION           TEXT NOT NULL,
   SCHEDULE_START_DATE  DATE NOT NULL,
   SCHEDULE_END_DATE    DATE,
   MONDAY               BOOL NOT NULL DEFAULT 0,
   TUESDAY              BOOL NOT NULL DEFAULT 0,
   WEDNESDAY            BOOL NOT NULL DEFAULT 0,
   THURSDAY             BOOL NOT NULL DEFAULT 0,
   FRIDAY               BOOL NOT NULL DEFAULT 0,
   SATURDAY             BOOL NOT NULL DEFAULT 0,
   SUNDAY               BOOL NOT NULL DEFAULT 0,
   HOLIDAYS_ONLY        BOOL NOT NULL DEFAULT 0,
   SCHEDULE_MESSAGE     TEXT,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);

CREATE TABLE AttractionHoursSchedule (
   ATTRACTION                      TEXT NOT NULL,
   SCHEDULE_START_DATE             DATE NOT NULL,
   SCHEDULE_END_DATE               DATE,
   WEEKDAY_START_TIME              VARCHAR(16) NOT NULL,
   WEEKDAY_END_TIME                VARCHAR(16) NOT NULL,
   WEEKEND_HOLIDAY_START_TIME      VARCHAR(16) NOT NULL,
   WEEKEND_HOLIDAY_END_TIME        VARCHAR(16) NOT NULL,
   PRIMARY KEY ( ATTRACTION, SCHEDULE_START_DATE )
);
"""


def _hours_card( title: str, status: str, extra: str = '' ) -> str:
   return (
      f'<a class="col3" href="/tz/{ title }">'
      f'<div class="col3title">{ title }</div>'
      f'<span class="opentxt">{ status }</span>{ extra }</a>'
   )


def _write_hours(
      path: Path,
      names: list[ str ],
      hours: list[ AttractionHours ],
      openings: list[ HoursOpening ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( HOURS_SCHEMA )
   connection.executemany(
      """   INSERT INTO Attraction (
               NAME,
               INFO_LINK,
               WEEKDAY_START_MONTH,
               WEEKDAY_END_MONTH,
               WEEKEND_START_MONTH,
               WEEKEND_END_MONTH
            ) VALUES ( ?, ?, 5, 10, 5, 10 )
      """,
      [ ( name, f'/tz/{ name }' ) for name in names ],
   )

   for name, days, holidays in openings:
      connection.execute(
         f"""   INSERT INTO AttractionOpeningSchedule (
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
                  HOLIDAYS_ONLY
               ) VALUES ( ?, '{ DateValues.date_key_string( date( 2026, 7, 29 ) ) }', ?, ?, ?, ?, ?, ?, ?, ?, ? )
         """,
         ( name, SEASON_END, *days, holidays ),
      )
   connection.executemany(
      f"""   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            ) VALUES ( ?, '{ DateValues.time_key_string( time( 8, 30 ) ) }', '{ DateValues.time_key_string( time( 9, 0 ) ) }', '{ DateValues.time_key_string( time( 18, 0 ) ) }', '{ DateValues.time_key_string( time( 19, 0 ) ) }' )
      """,
      [ ( DateValues.date_key_string( date( 2026, 9, 1 ) ), ), ( DateValues.date_key_string( date( 2026, 9, 5 ) ), ) ],
   )
   connection.executemany(
      """   INSERT INTO AttractionHoursSchedule (
               ATTRACTION,
               SCHEDULE_START_DATE,
               SCHEDULE_END_DATE,
               WEEKDAY_START_TIME,
               WEEKDAY_END_TIME,
               WEEKEND_HOLIDAY_START_TIME,
               WEEKEND_HOLIDAY_END_TIME
            ) VALUES ( ?, ?, ?, ?, ?, ?, ? )
      """,
      hours,
   )
   connection.commit()
   connection.close()


def _hour_rows( database: Path, name: str ) -> list[ sqlite3.Row ]:
   connection = sqlite3.connect( database )
   connection.row_factory = sqlite3.Row
   rows = connection.execute(
      """   SELECT *
            FROM AttractionHoursSchedule
            WHERE ATTRACTION = ?
            ORDER BY SCHEDULE_START_DATE
      """,
      ( name, ),
   ).fetchall()
   connection.close()
   return rows


def _check_hours(
      database: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   CheckReport.reset_fixed_count()
   result = CHECKER.check_schedules( database, HOURS_DAY )
   return CheckResult( result, capsys.readouterr().out )



def _prepare_christmas( database: Path ) -> None:
   connection = sqlite3.connect( database )
   connection.execute(
      """   UPDATE Attraction
            SET WEEKDAY_END_MONTH = 12,
                WEEKEND_END_MONTH = 12
      """
   )
   connection.execute(
      f"""   UPDATE AttractionOpeningSchedule
            SET SCHEDULE_END_DATE = '{ DateValues.date_key_string( date( 2026, 12, 31 ) ) }'
      """
   )
   connection.executemany(
      f"""   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            ) VALUES ( ?, '{ DateValues.time_key_string( time( 8, 30 ) ) }', ?, '{ DateValues.time_key_string( time( 18, 0 ) ) }', ? )
      """,
      [
         ( DATE_2026_11_16, TIME_09_00, TIME_19_00 ),
         ( DateValues.date_key_string( date( 2026, 11, 21 ) ), TIME_09_00, TIME_19_00 ),
         ( DateValues.date_key_string( date( 2026, 12, 25 ) ), DateValues.time_key_string( time( 11, 0 ) ), DateValues.time_key_string( time( 16, 0 ) ) ),
         ( DATE_2026_12_26, TIME_09_00, TIME_19_00 ),
         ( DateValues.date_key_string( date( 2026, 12, 28 ) ), TIME_09_00, TIME_19_00 ),
      ],
   )
   connection.commit()
   connection.close()


def Test_CheckSchedules_TestWeekendHolidayMismatch_ExpectNoEnd(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         WindowSchedule( ZOOM, DATE_2026_01_01, DATE_2026_12_31, [ 1, 1, 1, 1, 1, 1, 1 ], 0 ),
         WindowSchedule( SPLASH, DATE_2026_01_01, DATE_2026_12_31, [ 1, 0, 0, 0, 0, 0, 0 ], 0 ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( 'https://www.torontozoo.com/tickets/zoomobile', ZOOM, OPEN_WEEKENDS_HOLIDAYS ),
         PageCard( 'https://www.torontozoo.com/tz/kidszoo', TestPlaces.exhibits.KIDS_ZOO, OPEN_DAILY ),
         PageCard( 'https://www.torontozoo.com/tz/splash', SPLASH, CLOSED_FOR_THE_SEASON ),
      ] ),
   )
   pattern = WeekdayWindow.parse( OPEN_WEEKENDS_HOLIDAYS )
   detail = OpeningWindow.detail( OpeningWindow( TODAY, None, pattern ) )

   result, output = _check( database, capsys )
   rows = _rows( database, ZOOM )

   assert result == 0
   assert ExhibitRegionColors.listed_region( ZOOM ) in output
   assert detail in output
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == TODAY.isoformat()
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == None
   assert rows[ 0 ][ 'SATURDAY' ] == 1
   assert rows[ 0 ][ 'SUNDAY' ] == 1
   assert rows[ 0 ][ 'MONDAY' ] == 0
   assert rows[ 0 ][ 'HOLIDAYS_ONLY' ] == 1
   assert _rows( database, SPLASH )[ 0 ][ 'MONDAY' ] == 1
   assert CheckReport.fixed_count == 1


def Test_CheckSchedules_TestWindowEndingTomorrow_ExpectNoEnd(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   tomorrow = TODAY + timedelta( days=1 )
   _write_database(
      database,
      [ WindowSchedule( ZOOM, DATE_2026_01_01, tomorrow.isoformat(), [ 1, 1, 1, 1, 1, 1, 1 ], 0 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( 'https://www.torontozoo.com/tickets/zoomobile', ZOOM, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, capsys )
   rows = _rows( database, ZOOM )

   assert result == 0
   assert OpeningWindow.detail( OpeningWindow(
      TODAY,
      None,
      WeekdayWindow.parse( OPEN_DAILY ),
   ) ) in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == TODAY.isoformat()
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == None


def Test_CheckSchedules_TestMatchingDaysPastTwoWeeks_ExpectNoEnd(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ WindowSchedule( ZOOM, DATE_2026_01_01, DATE_2026_12_31, [ 1, 1, 1, 1, 1, 1, 1 ], 0 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( 'https://www.torontozoo.com/tickets/zoomobile', ZOOM, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, capsys )
   rows = _rows( database, ZOOM )

   assert result == 0
   assert OpeningWindow.detail( OpeningWindow(
      TODAY,
      None,
      WeekdayWindow.parse( OPEN_DAILY ),
   ) ) in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == TODAY.isoformat()
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == None


def Test_CheckSchedules_TestBothPairs_ExpectWrittenHours(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours( database, [ ZOOM ], [], [ HoursOpening( ZOOM, DAILY, 0 ) ] )
   _install_page(
      monkeypatch,
      _hours_card(
         ZOOM,
         OPEN_DAILY,
         STRONG_WEEKDAYS_10_00AM_4_00PM_WEEKENDS_HOLIDAYS_1,
      ),
   )

   result, output = _check_hours( database, capsys )
   rows = _hour_rows( database, ZOOM )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert f'{ TIME_10_00_AM } to { TIME_4_00_PM } on weekdays and { TIME_10_00_AM } to { TIME_5_30_PM } on weekends and holidays' in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == HOURS_DAY.isoformat()
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == SEASON_END
   assert rows[ 0 ][ 'WEEKDAY_START_TIME' ] == TIME_10_00_AM
   assert rows[ 0 ][ 'WEEKDAY_END_TIME' ] == TIME_4_00_PM
   assert rows[ 0 ][ 'WEEKEND_HOLIDAY_START_TIME' ] == TIME_10_00_AM
   assert rows[ 0 ][ 'WEEKEND_HOLIDAY_END_TIME' ] == TIME_5_30_PM


def Test_CheckSchedules_TestMatchingHours_ExpectNoWrite(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ ZOOM ],
      [ AttractionHours( ZOOM, DATE_2026_07_29, SEASON_END, TIME_10_00_AM, TIME_4_00_PM, TIME_10_00_AM, TIME_5_30_PM ) ],
      [ HoursOpening( ZOOM, DAILY, 0 ) ],
   )
   _install_page(
      monkeypatch,
      _hours_card(
         ZOOM,
         OPEN_DAILY,
         STRONG_WEEKDAYS_10_00AM_4_00PM_WEEKENDS_HOLIDAYS_1,
      ),
   )

   result, output = _check_hours( database, capsys )
   rows = _hour_rows( database, ZOOM )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert SET_THE_ATTRACTION_HOURS not in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == DATE_2026_07_29


def Test_CheckSchedules_TestEarlierEnd_ExpectExtended(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ ZOOM ],
      [ AttractionHours( ZOOM, DATE_2026_07_29, DateValues.date_key_string( date( 2026, 9, 7 ) ), TIME_10_00_AM, TIME_4_00_PM, TIME_10_00_AM, TIME_5_30_PM ) ],
      [ HoursOpening( ZOOM, DAILY, 0 ) ],
   )
   _install_page(
      monkeypatch,
      _hours_card(
         ZOOM,
         OPEN_DAILY,
         STRONG_WEEKDAYS_10_00AM_4_00PM_WEEKENDS_HOLIDAYS_1,
      ),
   )

   result, output = _check_hours( database, capsys )
   rows = _hour_rows( database, ZOOM )
   current = rows[ -1 ]

   assert result == 0
   assert 'Extended the attraction hours through ' in output
   assert current[ 'SCHEDULE_START_DATE' ] == HOURS_DAY.isoformat()
   assert current[ 'SCHEDULE_END_DATE' ] == SEASON_END
   assert current[ 'WEEKDAY_END_TIME' ] == TIME_4_00_PM
   assert current[ 'WEEKEND_HOLIDAY_END_TIME' ] == TIME_5_30_PM


def Test_CheckSchedules_TestLaterEnd_ExpectTrimmed(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ ZOOM ],
      [ AttractionHours( ZOOM, DATE_2026_07_29, DATE_2026_12_31, TIME_10_00_AM, TIME_4_00_PM, TIME_10_00_AM, TIME_5_30_PM ) ],
      [ HoursOpening( ZOOM, DAILY, 0 ) ],
   )
   _install_page(
      monkeypatch,
      _hours_card(
         ZOOM,
         OPEN_DAILY,
         STRONG_WEEKDAYS_10_00AM_4_00PM_WEEKENDS_HOLIDAYS_1,
      ),
   )

   result, output = _check_hours( database, capsys )
   current = _hour_rows( database, ZOOM )[ -1 ]

   assert result == 0
   assert 'Trimmed the attraction hours through ' in output
   assert current[ 'SCHEDULE_START_DATE' ] == HOURS_DAY.isoformat()
   assert current[ 'SCHEDULE_END_DATE' ] == SEASON_END


def Test_CheckSchedules_TestWeekendSpan_ExpectStoredWeekdays(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ SPLASH ],
      [ AttractionHours( SPLASH, DATE_2026_07_29, SEASON_END, TIME_10_00_AM, TIME_4_00_PM, TIME_11_00_AM, TIME_6_00_PM ) ],
      [ HoursOpening( SPLASH, WEEKEND, 0 ) ],
   )
   _install_page(
      monkeypatch,
      _hours_card( SPLASH, 'Open Weekends', '<strong>11:00am - 5:00pm</strong>' ),
   )

   result, output = _check_hours( database, capsys )
   current = _hour_rows( database, SPLASH )[ -1 ]

   assert result == 0
   assert f'{ TIME_10_00_AM } to { TIME_4_00_PM } on weekdays and { TIME_11_00_AM } to { TIME_5_00_PM } on weekends and holidays' in output
   assert current[ 'WEEKDAY_START_TIME' ] == TIME_10_00_AM
   assert current[ 'WEEKDAY_END_TIME' ] == TIME_4_00_PM
   assert current[ 'WEEKEND_HOLIDAY_START_TIME' ] == TIME_11_00_AM
   assert current[ 'WEEKEND_HOLIDAY_END_TIME' ] == TIME_5_00_PM


def Test_CheckSchedules_TestDuringZooHours_ExpectHeaderHours(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours( database, [ GREENHOUSE ], [], [ HoursOpening( GREENHOUSE, DAILY, 0 ) ] )
   card = _hours_card( GREENHOUSE, OPEN_DAILY, '<strong>During Zoo Hours</strong>' )
   _install_page(
      monkeypatch,
      'Weekdays: 9:30am - 4:30pm Weekends: 9:30am - 6:00pm' + card,
   )

   result, output = _check_hours( database, capsys )
   rows = _hour_rows( database, GREENHOUSE )

   assert result == 0
   assert f'{ TIME_9_30_AM } to { TIME_4_30_PM } on weekdays and { TIME_9_30_AM } to { TIME_6_00_PM } on weekends and holidays' in output
   assert len( rows ) == 1
   assert rows[ 0 ][ 'WEEKDAY_END_TIME' ] == TIME_4_30_PM
   assert rows[ 0 ][ 'WEEKEND_HOLIDAY_END_TIME' ] == TIME_6_00_PM


def Test_CheckSchedules_TestNoPublishedClock_ExpectNoWrite(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ ZOOM, SPLASH, KANGAROO_WALK_THRU ],
      [],
      [
         HoursOpening( ZOOM, DAILY, 0 ),
         HoursOpening( KANGAROO_WALK_THRU, WEEKEND, 1 ),
      ],
   )
   _install_page(
      monkeypatch,
      _hours_card( ZOOM, OPEN_DAILY, STRONG_WEATHER_PERMITTING_STRONG )
      + _hours_card( SPLASH, CLOSED_FOR_THE_SEASON, '<strong>10:30am - 6:00pm</strong>' )
      + _hours_card(
         KANGAROO_WALK_THRU,
         OPEN_WEEKENDS_HOLIDAYS,
         '<strong>Times May Vary</strong>',
      ),
   )

   result, output = _check_hours( database, capsys )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert SET_THE_ATTRACTION_HOURS not in output
   assert _hour_rows( database, ZOOM ) == []
   assert _hour_rows( database, SPLASH ) == []


def Test_CheckSchedules_TestTourDescription_ExpectWeekendHours(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   carousel = TestPlaces.attractions.CONSERVATION_CAROUSEL
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ carousel ],
      [ AttractionHours( carousel, DATE_2026_07_29, SEASON_END, TIME_9_30_AM, TIME_6_00_PM, TIME_9_30_AM, DateValues.display_time_string( time( 19, 0 ) ) ) ],
      [ HoursOpening( carousel, WEEKEND, 1 ) ],
   )
   _install_page(
      monkeypatch,
      _hours_card( carousel, OPEN_WEEKENDS_HOLIDAYS, STRONG_WEATHER_PERMITTING_STRONG ),
   )

   def tour_description( cls: type, href: str ) -> str:
      return '<strong>10:00am - 4:30pm</strong><strong>Weather Permitting</strong>'

   monkeypatch.setattr(
      AttractionHoursReader,
      'tour_description',
      classmethod( tour_description ),
   )

   result, output = _check_hours( database, capsys )
   current = _hour_rows( database, carousel )[ -1 ]

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert f'{ TIME_9_30_AM } to { TIME_6_00_PM } on weekdays and { TIME_10_00_AM } to { TIME_4_30_PM } on weekends and holidays' in output
   assert current[ 'WEEKDAY_START_TIME' ] == TIME_9_30_AM
   assert current[ 'WEEKDAY_END_TIME' ] == TIME_6_00_PM
   assert current[ 'WEEKEND_HOLIDAY_START_TIME' ] == TIME_10_00_AM
   assert current[ 'WEEKEND_HOLIDAY_END_TIME' ] == TIME_4_30_PM


def Test_CheckSchedules_TestShorterZooHours_ExpectEndBeforeThatDay(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours( database, [ ZOOM ], [], [ HoursOpening( ZOOM, DAILY, 0 ) ] )
   connection = sqlite3.connect( database )
   connection.execute(
      f"""   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            ) VALUES ( '{ DateValues.date_key_string( date( 2026, 10, 10 ) ) }', '{ DateValues.time_key_string( time( 8, 30 ) ) }', '{ DateValues.time_key_string( time( 11, 0 ) ) }', '{ DateValues.time_key_string( time( 14, 0 ) ) }', '{ DateValues.time_key_string( time( 15, 0 ) ) }' )
      """
   )
   connection.commit()
   connection.close()
   _install_page(
      monkeypatch,
      _hours_card( ZOOM, OPEN_DAILY, STRONG_10_00AM_4_30PM_STRONG ),
   )

   result, output = _check_hours( database, capsys )
   current = _hour_rows( database, ZOOM )[ -1 ]

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert 'through October 9' in output
   assert current[ 'SCHEDULE_END_DATE' ] == DateValues.date_key_string( date( 2026, 10, 9 ) )
   assert current[ 'WEEKDAY_END_TIME' ] == TIME_4_30_PM


def Test_CheckSchedules_TestScheduleAndHours_ExpectOneFix(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours( database, [ ZOOM ], [], [ HoursOpening( ZOOM, DAILY, 0 ) ] )
   connection = sqlite3.connect( database )
   connection.execute(
      f"""   UPDATE AttractionOpeningSchedule
            SET SCHEDULE_END_DATE = '{ DateValues.date_key_string( date( 2026, 9, 7 ) ) }'
      """
   )
   connection.commit()
   connection.close()
   _install_page(
      monkeypatch,
      _hours_card( ZOOM, OPEN_DAILY, STRONG_10_00AM_4_30PM_STRONG ),
   )

   result, output = _check_hours( database, capsys )
   day_line = next(
      line for line in output.splitlines() if f'{ TIME_10_00_AM } to { TIME_4_30_PM }' in line
   )

   assert result == 0
   assert CheckReport.fixed_count == 1
   assert f'Extended the schedule through { DateValues.display_date_string( date( 2026, 10, 31 ) ) }.' in output
   assert CheckReport.text( 'format.bulletItem' ) in day_line
   assert f'from { TIME_10_00_AM } to { TIME_4_30_PM }' in day_line
   assert SET_THE_ATTRACTION_HOURS not in output


def Test_CheckSchedules_TestChristmasZooHours_ExpectHoursResumeAfterChristmas(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours( database, [ ZOOM ], [], [ HoursOpening( ZOOM, DAILY, 0 ) ] )
   _prepare_christmas( database )
   _install_page(
      monkeypatch,
      _hours_card( ZOOM, OPEN_DAILY, STRONG_10_00AM_4_30PM_STRONG ),
   )
   CheckReport.reset_fixed_count()
   result = CHECKER.check_schedules( database, date( 2026, 11, 16 ) )
   output = capsys.readouterr().out
   rows = _hour_rows( database, ZOOM )

   assert result == 0
   assert CheckReport.fixed_count == 2
   assert len( rows ) == 2
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == DATE_2026_11_16
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == DATE_2026_12_24
   assert rows[ 1 ][ 'SCHEDULE_START_DATE' ] == DATE_2026_12_26
   assert rows[ 1 ][ 'SCHEDULE_END_DATE' ] == DATE_2026_12_31
   assert output.count( ZOOM ) == 1
   assert output.count( 'Set the attraction hours from' ) == 1
   bullet = CheckReport.text( 'format.bulletItem' )
   assert f'Set the attraction hours from { TIME_10_00_AM } to { TIME_4_30_PM }:' in output
   assert bullet + f'through { DateValues.display_date_string( date( 2026, 12, 24 ) ) }.' in output
   assert bullet + f'from { DateValues.display_date_string( date( 2026, 12, 26 ) ) } through { DateValues.display_date_string( date( 2026, 12, 31 ) ) }.' in output


def Test_CheckSchedules_TestChristmasInsideStoredHours_ExpectSplitAroundChristmas(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _write_hours(
      database,
      [ ZOOM ],
      [ AttractionHours( ZOOM, DATE_2026_07_29, DATE_2026_12_31, TIME_10_00_AM, TIME_4_30_PM, TIME_10_00_AM, TIME_4_30_PM ) ],
      [ HoursOpening( ZOOM, DAILY, 0 ) ],
   )
   _prepare_christmas( database )
   _install_page(
      monkeypatch,
      _hours_card( ZOOM, OPEN_DAILY, STRONG_10_00AM_4_30PM_STRONG ),
   )
   CheckReport.reset_fixed_count()
   result = CHECKER.check_schedules( database, date( 2026, 11, 16 ) )
   output = capsys.readouterr().out
   rows = _hour_rows( database, ZOOM )

   assert result == 0
   assert CheckReport.fixed_count == 2
   assert len( rows ) == 2
   assert rows[ 0 ][ 'SCHEDULE_START_DATE' ] == DATE_2026_11_16
   assert rows[ 0 ][ 'SCHEDULE_END_DATE' ] == DATE_2026_12_24
   assert rows[ 1 ][ 'SCHEDULE_START_DATE' ] == DATE_2026_12_26
   assert rows[ 1 ][ 'SCHEDULE_END_DATE' ] == DATE_2026_12_31
   assert 'through December 24' in output
   assert 'from December 26' in output
