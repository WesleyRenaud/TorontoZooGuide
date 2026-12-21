from __future__ import annotations

from datetime import date
from datetime import time
from datetime import timedelta
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.check_email_renderer import CheckEmailRenderer
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.check_report import CheckReport
from tools.checks.check_report_parser import CheckReportParser
from tools.checks.guardians_talk_comparison import GuardiansTalkComparison
from tools.checks.guardians_talk_detail_image import GuardiansTalkDetailImage
from tools.checks.guardians_talk_listing import GuardiansTalkListing
from tools.checks.guardians_talk_schedule_checker import GuardiansTalkScheduleChecker as CHECKER
from tools.checks.website_page import WebsitePage

AMUR_TIGER = TestPlaces.animals.AMUR_TIGER
DOMESTIC_GOAT = 'Domestic Goat'
GIRAFFE_HOUSE = TestPlaces.exhibits.GIRAFFE_HOUSE
OTHER_CLOCK = DateValues.display_time_string( time( 11, 0 ) )
SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 = f'Set the schedule for { DateValues.display_date_string( date( 2026, 11, 5 ) ) }.'
WEST_CAUCASIAN_TUR = 'West Caucasian tur'

class WeekdayFlags( NamedTuple ):
   monday: int
   tuesday: int
   wednesday: int
   thursday: int
   friday: int
   saturday: int
   sunday: int


class CatalogListing( NamedTuple ):
   name: str
   location: str


class CatalogWithEnclosure( NamedTuple ):
   name: str
   location: str
   enclosure_name: str | None


class TalkSchedule( NamedTuple ):
   name: str
   location: str
   start: str
   end: str | None
   talk_time: str
   weekdays: set[ int ]


class TalkScheduleDetail( NamedTuple ):
   name: str
   location: str
   enclosure_name: str | None
   start: str
   end: str | None
   talk_time: str
   weekdays: set[ int ]


class TalkSlot( NamedTuple ):
   talk_time: str
   name: str
   location: str


class TalkDay( NamedTuple ):
   scheduled_date: date
   talks: list[ TalkSlot ]


class CheckResult( NamedTuple ):
   code: int
   output: str


TALK = TestPlaces.animals.SNOW_LEOPARD
LOCATION = TestPlaces.exhibits.EURASIA_WILDS
WEBSITE_LOCATION = 'Eurasia'
CLOCK = DateValues.display_time_string( time( 13, 0 ) )
WEBSITE_CLOCK = '1:00pm'
WEBSITE_OTHER_CLOCK = '11:00am'
TODAY = date( 2026, 11, 1 )
THURSDAY = date( 2026, 11, 5 )
NEXT_THURSDAY = THURSDAY + timedelta( days=7 )
AFTER_WINDOW = NEXT_THURSDAY + timedelta( days=7 )
SCHEMA = """
CREATE TABLE MeetTheGuardiansTalk (
   NAME             TEXT NOT NULL,
   LOCATION         TEXT NOT NULL,
   ENCLOSURE_NAME   TEXT,
   X_COORD          FLOAT NOT NULL DEFAULT 0,
   Y_COORD          FLOAT NOT NULL DEFAULT 0,
   MAXIMUM_DURATION INTEGER NOT NULL DEFAULT 0,
   PRIMARY KEY ( NAME, LOCATION, ENCLOSURE_NAME )
);

CREATE TABLE GuardiansTalkSchedule (
   TALK_NAME            TEXT NOT NULL,
   LOCATION             TEXT NOT NULL,
   ENCLOSURE_NAME       TEXT,
   SCHEDULE_START_DATE  DATE NOT NULL,
   SCHEDULE_END_DATE    DATE,
   MONDAY               BOOL NOT NULL DEFAULT 0,
   TUESDAY              BOOL NOT NULL DEFAULT 0,
   WEDNESDAY            BOOL NOT NULL DEFAULT 0,
   THURSDAY             BOOL NOT NULL DEFAULT 0,
   FRIDAY               BOOL NOT NULL DEFAULT 0,
   SATURDAY             BOOL NOT NULL DEFAULT 0,
   SUNDAY               BOOL NOT NULL DEFAULT 0,
   TALK_TIME            TEXT NOT NULL,
   SCHEDULE_MESSAGE     TEXT,
   PRIMARY KEY (
      TALK_NAME,
      LOCATION,
      ENCLOSURE_NAME,
      TALK_TIME,
      SCHEDULE_START_DATE
   )
);

CREATE TABLE GuardiansTalkAnimal (
   TALK_NAME       TEXT NOT NULL,
   LOCATION        TEXT NOT NULL,
   ENCLOSURE_NAME  TEXT,
   SPECIES         TEXT NOT NULL,
   EXHIBIT         TEXT NOT NULL
);

CREATE TABLE GuardiansTalkCancellation (
   TALK_NAME          TEXT NOT NULL,
   LOCATION           TEXT NOT NULL,
   ENCLOSURE_NAME     TEXT,
   CANCELLATION_DATE  DATE NOT NULL,
   TALK_TIME          TEXT NOT NULL,
   PRIMARY KEY (
      TALK_NAME,
      LOCATION,
      ENCLOSURE_NAME,
      CANCELLATION_DATE,
      TALK_TIME
   )
);
"""




def _weekday_values( weekdays: set[ int ] ) -> WeekdayFlags:
   flags = [ 1 if index in weekdays else 0 for index in range( 7 ) ]
   return WeekdayFlags( flags[ 0 ], flags[ 1 ], flags[ 2 ], flags[ 3 ], flags[ 4 ], flags[ 5 ], flags[ 6 ] )


def _catalog_row(
      row: CatalogListing | CatalogWithEnclosure,
      ) -> CatalogWithEnclosure:
   if len( row ) == 2:
      return CatalogWithEnclosure( row[ 0 ], row[ 1 ], None )

   return CatalogWithEnclosure( *row )


def _schedule_row(
      row: TalkSchedule | TalkScheduleDetail,
      ) -> TalkScheduleDetail:
   if len( row ) == 6:
      return TalkScheduleDetail( row[ 0 ], row[ 1 ], None, row[ 2 ], row[ 3 ], row[ 4 ], row[ 5 ] )

   return TalkScheduleDetail( *row )


def _write_database(
      path: Path,
      catalog: list[ CatalogListing | CatalogWithEnclosure ],
      schedules: list[ TalkSchedule | TalkScheduleDetail ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      """   INSERT INTO MeetTheGuardiansTalk (
               NAME,
               LOCATION,
               ENCLOSURE_NAME
            ) VALUES ( ?, ?, ? )
      """,
      [ _catalog_row( row ) for row in catalog ],
   )

   for row in schedules:
      name, location, enclosure, start, end, talk_time, weekdays = _schedule_row( row )
      connection.execute(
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
                  TALK_TIME
               ) VALUES ( ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ? )
         """,
         (
            name,
            location,
            enclosure,
            start,
            end,
            *_weekday_values( weekdays ),
            talk_time,
         ),
      )

   connection.commit()
   connection.close()


def _page( days: list[ TalkDay ] ) -> str:
   parts = [ '<div class="programme-schedule">' ]

   for scheduled_date, talks in days:
      weekday = scheduled_date.strftime( '%A' )
      month = scheduled_date.strftime( '%B' )
      parts.append( f'<div class="cstrong">{ weekday }, { month } { scheduled_date.day }</div>' )

      for talk_time, name, location in talks:
         parts.append(
            '<div class="aname">'
            f'{ name }</div><div class="talklocation">{ location }</div>{ talk_time }'
         )

   parts.append( '</div>' )
   return ''.join( parts )


def _install_page(
      monkeypatch: pytest.MonkeyPatch,
      page: str ) -> None:
   def fetch_text( url: str ) -> str:
      return page

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _schedule_end( path: Path, name: str ) -> str:
   connection = sqlite3.connect( path )
   row = connection.execute(
      """   SELECT SCHEDULE_END_DATE
            FROM GuardiansTalkSchedule
            WHERE TALK_NAME = ?
      """,
      ( name, ),
   ).fetchone()
   connection.close()
   return row[ 0 ]


def _cancellations( path: Path, name: str ) -> list[ str ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      """   SELECT CANCELLATION_DATE
            FROM GuardiansTalkCancellation
            WHERE TALK_NAME = ?
            ORDER BY CANCELLATION_DATE
      """,
      ( name, ),
   ).fetchall()
   connection.close()
   return [ row[ 0 ] for row in rows ]


def _schedule_count( path: Path, name: str ) -> int:
   connection = sqlite3.connect( path )
   row = connection.execute(
      """   SELECT COUNT( * )
            FROM GuardiansTalkSchedule
            WHERE TALK_NAME = ?
      """,
      ( name, ),
   ).fetchone()
   connection.close()
   return row[ 0 ]


def _check( database: Path, capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   result = CHECKER.check_schedules( database, TODAY )
   return CheckResult( result, capsys.readouterr().out )


def _email( output: str, issues: int ) -> str:
   label = CheckReportParser.format_error_count( issues )
   counts = CheckReportParser.format_counts( talks=issues )
   body = (
      f'{ output }\n'
      f'{ counts }\n\n'
      f'{ label }\n'
   )
   return CheckEmailRenderer.render_html( body, 1 if issues else 0 )


def Test_ParseHeading_TestJanuaryAfterDecember_ExpectNextYear() -> None:
   today = date( 2026, 12, 28 )

   parsed = GuardiansTalkComparison.parse_heading( 'Friday, January 2', today )

   assert parsed == date( today.year + 1, 1, 2 )


def Test_ParseHeading_TestDecemberBeforeJanuary_ExpectPreviousYear() -> None:
   today = date( 2027, 1, 2 )

   parsed = GuardiansTalkComparison.parse_heading( 'Wednesday, December 30', today )

   assert parsed == date( today.year - 1, 12, 30 )


def Test_CheckSchedules_TestClosedToday_ExpectTodayFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   tomorrow = TODAY + timedelta( days=1 )
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ), CatalogListing( DOMESTIC_GOAT, LOCATION ) ],
      [
         TalkSchedule(
            DOMESTIC_GOAT,
            LOCATION,
            TODAY.isoformat(),
            tomorrow.isoformat(),
            CLOCK,
            { TODAY.weekday() },
         ),
         TalkSchedule(
            TALK,
            LOCATION,
            tomorrow.isoformat(),
            ( tomorrow + timedelta( days=1 ) ).isoformat(),
            CLOCK,
            { tomorrow.weekday() },
         ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( TODAY, [ TalkSlot( WEBSITE_CLOCK, WEST_CAUCASIAN_TUR, WEBSITE_LOCATION ) ] ),
         TalkDay( tomorrow, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
      ] ),
   )

   result, output = _check( database, capsys )

   assert result == 1
   assert WEST_CAUCASIAN_TUR in output
   assert DOMESTIC_GOAT in output
   assert CheckReport.text( 'checks.removedSchedule' ) in output
   assert _schedule_count( database, DOMESTIC_GOAT ) == 0
   assert CheckReport.text( 'checks.websiteDatesCompared' ) + TODAY.isoformat() in output


def Test_CheckSchedules_TestOtherEnclosureSchedule_ExpectIgnored(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   friday = date( 2026, 11, 6 )
   saturday = friday + timedelta( days=1 )
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogWithEnclosure( TALK, LOCATION, TestPlaces.enclosures.INDOOR ) ],
      [
         TalkScheduleDetail(
            TALK,
            LOCATION,
            None,
            friday.isoformat(),
            ( saturday + timedelta( days=1 ) ).isoformat(),
            CLOCK,
            { friday.weekday() },
         ),
         TalkScheduleDetail(
            TALK,
            LOCATION,
            TestPlaces.enclosures.INDOOR,
            saturday.isoformat(),
            ( saturday + timedelta( days=1 ) ).isoformat(),
            CLOCK,
            { saturday.weekday() },
         ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( friday, [] ),
         TalkDay( saturday, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
      ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 0 ) in output


def Test_CheckSchedules_TestTalkWithTwoEnclosures_ExpectKept(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         CatalogWithEnclosure( TALK, LOCATION, GIRAFFE_HOUSE ),
         CatalogWithEnclosure( TALK, LOCATION, TestPlaces.enclosures.OUTDOOR ),
      ],
      [
         TalkScheduleDetail(
            TALK,
            LOCATION,
            GIRAFFE_HOUSE,
            THURSDAY.isoformat(),
            NEXT_THURSDAY.isoformat(),
            CLOCK,
            { THURSDAY.weekday() },
         ),
         TalkScheduleDetail(
            TALK,
            LOCATION,
            TestPlaces.enclosures.OUTDOOR,
            THURSDAY.isoformat(),
            NEXT_THURSDAY.isoformat(),
            CLOCK,
            { THURSDAY.weekday() },
         ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
         TalkDay( NEXT_THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
      ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.scheduledInAppOnly', 0 ) in output
   assert CheckReport.text( 'checks.removedSchedule' ) not in output
   assert _schedule_count( database, TALK ) == 2


def Test_CheckSchedules_TestAppTalkAfterWindow_ExpectScheduleRemoved(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( AMUR_TIGER, LOCATION ), CatalogListing( TALK, LOCATION ) ],
      [
         TalkSchedule(
            AMUR_TIGER,
            LOCATION,
            TODAY.isoformat(),
            ( TODAY + timedelta( days=1 ) ).isoformat(),
            OTHER_CLOCK,
            { TODAY.weekday() },
         ),
         TalkSchedule(
            TALK,
            LOCATION,
            THURSDAY.isoformat(),
            AFTER_WINDOW.isoformat(),
            CLOCK,
            { THURSDAY.weekday() },
         ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( TODAY, [ TalkSlot( '11:00am', 'Amur tiger', WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   talk = GuardiansTalkListing( name=TALK, location=LOCATION )
   assert result == 0
   assert f'  { GuardiansTalkComparison.label( talk ) }' in output
   assert CheckReport.text( 'checks.removedSchedule' ) in output
   assert _schedule_count( database, TALK ) == 0
   assert AMUR_TIGER not in output
   assert THURSDAY.isoformat() not in output


def Test_CheckSchedules_TestAppOnlyInsideWindow_ExpectScheduleRemoved(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         THURSDAY.isoformat(),
         ( THURSDAY + timedelta( days=1 ) ).isoformat(),
         CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page( monkeypatch, _page( [ TalkDay( THURSDAY, [] ) ] ) )
   connection = sqlite3.connect( database )
   connection.execute(
      """   INSERT INTO GuardiansTalkAnimal (
               TALK_NAME,
               LOCATION,
               ENCLOSURE_NAME,
               SPECIES,
               EXHIBIT )
            VALUES ( ?, ?, NULL, ?, ? )
      """,
      ( TALK, LOCATION, TALK, LOCATION ),
   )
   connection.commit()
   connection.close()

   result, output = _check( database, capsys )

   talk = GuardiansTalkListing( name=TALK, location=LOCATION )
   photo = AnimalDetailImage.source( LOCATION, TALK )
   assert result == 0
   assert f'  { GuardiansTalkComparison.label( talk ) }' in output
   assert photo in output
   assert CheckReport.text( 'checks.removedSchedule' ) in output
   assert _schedule_count( database, TALK ) == 0
   assert CheckReport.category_line( 'checks.scheduledInAppOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 0 ) in output
   html = _email( output, result )
   assert 'Guardians Talks' in html
   assert TALK in html
   assert CheckEmailRenderer.image_src( photo ) in html
   assert CheckReport.text( 'checks.scheduledInAppOnly' ) in html
   assert CheckReport.text( 'checks.removedSchedule' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestWebsiteOnly_ExpectWebsiteViolation(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ CatalogListing( TALK, LOCATION ) ], [] )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, WEST_CAUCASIAN_TUR, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   website_talk = GuardiansTalkListing(
      name=WEST_CAUCASIAN_TUR,
      location=WEBSITE_LOCATION,
   )
   assert result == 1
   assert f'  { GuardiansTalkComparison.label( website_talk ) }' in output
   assert f'  { GuardiansTalkComparison.label( GuardiansTalkListing( name=TALK, location=LOCATION ) ) }' not in output
   assert CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 1 ) in output
   html = _email( output, result )
   assert WEST_CAUCASIAN_TUR in html
   assert CheckReport.text( 'checks.scheduledOnWebsiteOnly' ) in html
   assert TALK not in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestCatalogTalkWithoutSchedule_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ CatalogListing( TALK, LOCATION ) ], [] )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert f'  { GuardiansTalkComparison.label( GuardiansTalkListing( name=TALK, location=LOCATION ) ) }' in output
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 0 ) in output
   assert CheckReport.text( 'checks.setScheduleFor' ) in output
   assert SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert _schedule_count( database, TALK ) == 1
   assert _schedule_end( database, TALK ) == THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckReport.text( 'checks.setScheduleFor' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestScheduleEndedBeforeWindow_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   ended = date( 2026, 10, 29 )
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         ended.isoformat(),
         ( ended + timedelta( days=1 ) ).isoformat(),
         OTHER_CLOCK,
         { ended.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert CheckReport.category_line( 'checks.scheduledOnWebsiteOnly', 0 ) in output
   assert CheckReport.text( 'checks.setScheduleFor' ) in output
   assert SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert _schedule_count( database, TALK ) == 1
   assert _schedule_end( database, TALK ) == THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckReport.text( 'checks.setScheduleFor' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestDifferentTime_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         THURSDAY.isoformat(),
         ( THURSDAY + timedelta( days=1 ) ).isoformat(),
         OTHER_CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert CheckReport.text( 'checks.setScheduleFor' ) in output
   assert SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert _schedule_end( database, TALK ) == THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckReport.text( 'checks.setScheduleFor' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestNamedEnclosure_ExpectEnclosureOnTheLine(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogWithEnclosure( TALK, LOCATION, GIRAFFE_HOUSE ) ],
      [ TalkScheduleDetail(
         TALK,
         LOCATION,
         GIRAFFE_HOUSE,
         THURSDAY.isoformat(),
         ( THURSDAY + timedelta( days=1 ) ).isoformat(),
         OTHER_CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   connection = sqlite3.connect( database )
   enclosure_name = connection.execute(
      """   SELECT ENCLOSURE_NAME
            FROM MeetTheGuardiansTalk
            WHERE NAME = ?
      """,
      ( TALK, ),
   ).fetchone()[ 0 ]
   connection.close()
   line = next(
      item
      for item in output.splitlines()
      if TALK in item
   )
   segments = line.split( CheckReport.text( 'format.middleDotJoin' ) )
   assert result == 0
   assert enclosure_name in segments[ 0 ]
   assert segments[ -1 ] != enclosure_name
   html = _email( output, result )
   assert enclosure_name in html


def Test_CheckSchedules_TestWebsiteWindowLonger_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         THURSDAY.isoformat(),
         ( THURSDAY + timedelta( days=1 ) ).isoformat(),
         CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
         TalkDay( NEXT_THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
      ] ),
   )

   result, output = _check( database, capsys )

   photo = GuardiansTalkDetailImage.source( LOCATION, TALK )
   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert photo in output
   assert CheckReport.text( 'checks.setScheduleFrom' ) in output
   assert f'{ DateValues.display_date_string( date( 2026, 11, 5 ) ) } through { DateValues.display_date_string( date( 2026, 11, 12 ) ) }.' in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert CheckReport.text( 'checks.websiteDatesNotInApp' ) not in output
   assert CheckReport.text( 'checks.appDatesNotOnWebsite' ) not in output
   assert _schedule_end( database, TALK ) == NEXT_THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckEmailRenderer.image_src( photo ) in html
   assert CheckReport.text( 'checks.setScheduleFrom' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestAppWindowLonger_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         THURSDAY.isoformat(),
         ( AFTER_WINDOW + timedelta( days=1 ) ).isoformat(),
         CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
         TalkDay( NEXT_THURSDAY, [] ),
      ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.setScheduleFor' ) in output
   assert SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert AFTER_WINDOW.isoformat() not in output
   assert CheckReport.text( 'checks.appDatesNotOnWebsite' ) not in output
   assert CheckReport.text( 'checks.websiteDatesNotInApp' ) not in output
   assert _schedule_end( database, TALK ) == THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckReport.text( 'checks.setScheduleFor' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestAppDateBetweenWebsiteDates_ExpectNoViolation(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         THURSDAY.isoformat(),
         AFTER_WINDOW.isoformat(),
         CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
         TalkDay( NEXT_THURSDAY, [] ),
         TalkDay( AFTER_WINDOW, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ),
      ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 0 ) in output
   assert CheckReport.text( 'checks.setScheduleFrom' ) not in output
   assert _schedule_end( database, TALK ) == AFTER_WINDOW.isoformat()
   assert _cancellations( database, TALK ) == []


def Test_CheckSchedules_TestAppWindowPastWebsite_ExpectWindowFixed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ CatalogListing( TALK, LOCATION ) ],
      [ TalkSchedule(
         TALK,
         LOCATION,
         TODAY.isoformat(),
         ( AFTER_WINDOW + timedelta( days=1 ) ).isoformat(),
         CLOCK,
         { THURSDAY.weekday() },
      ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ TalkDay( THURSDAY, [ TalkSlot( WEBSITE_CLOCK, TALK, WEBSITE_LOCATION ) ] ) ] ),
   )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 1 ) in output
   assert CheckReport.category_line( 'checks.scheduledInAppOnly', 0 ) in output
   assert CheckReport.text( 'checks.setScheduleFor' ) in output
   assert SET_THE_SCHEDULE_FOR_NOVEMBER_5_2026 in output
   assert f'{ CheckReport.text( "format.bulletItem" ) }{ CLOCK } Thu' in output
   assert AFTER_WINDOW.isoformat() not in output
   assert _schedule_end( database, TALK ) == THURSDAY.isoformat()
   html = _email( output, result )
   assert CheckReport.text( 'checks.setScheduleFor' ) in html
   assert CheckReport.text( 'checks.websiteDatesCompared' ) not in html


def Test_CheckSchedules_TestPageWithoutSchedule_ExpectMessageAndExitCode2(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ CatalogListing( TALK, LOCATION ) ], [] )
   _install_page( monkeypatch, '<html><body>Object moved</body></html>' )

   with pytest.raises( SystemExit ) as exit_info:
      CHECKER.check_schedules( database, TODAY )

   assert exit_info.value.code == CheckExitCode.COULD_NOT_FINISH
   assert capsys.readouterr().err == AppStringProvider.format(
      'checks.couldNotReadGuardiansTalkPage',
   ) + '\n'
