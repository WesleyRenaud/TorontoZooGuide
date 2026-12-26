from __future__ import annotations

from datetime import date
from datetime import time
from pathlib import Path
import sqlite3
from typing import NamedTuple

import pytest

from api.models import ZooHours
from api.shared.date_values import DateValues
from api.zoo_hours.data_access.zoo_hours_record import ZooHoursRecord
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage
from tools.checks.zoo_hours_checker import ZooHoursChecker as zoo_hours_checker
from tools.checks.zoo_hours_page import ZooHoursPage

NOW_THROUGH_TUESDAY_NOVEMBER_3_2026 = f'Now Through - { DateValues.format_display_weekday( date( 2026, 11, 3 ) ) }'
TIME_09_30 = DateValues.time_key_string( time( 9, 30 ) )
TIME_11_00 = DateValues.time_key_string( time( 11, 0 ) )
TIME_3_30_PM = DateValues.display_time_string( time( 15, 30 ) )
TIME_4_30_PM = DateValues.display_time_string( time( 16, 30 ) )
TIME_5_00_PM = DateValues.display_time_string( time( 17, 0 ) )
TIME_6_00_PM = DateValues.display_time_string( time( 18, 0 ) )
TIME_9_00_AM = DateValues.display_time_string( time( 9, 0 ) )
TIME_9_30_AM = DateValues.display_time_string( time( 9, 30 ) )
TIME_14_00 = DateValues.time_key_string( time( 14, 0 ) )
TIME_15_00 = DateValues.time_key_string( time( 15, 0 ) )
TIME_15_30 = DateValues.time_key_string( time( 15, 30 ) )
TIME_16_00 = DateValues.time_key_string( time( 16, 0 ) )
TIME_16_30 = DateValues.time_key_string( time( 16, 30 ) )

class ZooHoursRow( NamedTuple ):
   day: date
   early: str | None
   open_time: str
   last_admission: str
   close: str


class ZooHoursClocks( NamedTuple ):
   early: str | None
   open_time: str
   last_admission: str
   close: str


class CheckResult( NamedTuple ):
   code: int
   output: str


TODAY = date( 2026, 11, 3 )
WINTER = ZooHoursClocks( None, TIME_09_30, TIME_15_30, TIME_16_30 )
CHRISTMAS = ZooHoursClocks( None, TIME_11_00, TIME_15_00, TIME_16_00 )
SCHEMA = """
CREATE TABLE ZooHours (
   OPERATING_DATE DATE NOT NULL PRIMARY KEY,
   EARLY_ADMISSION_TIME TEXT,
   OPEN_TIME TEXT NOT NULL,
   LAST_ADMISSION_TIME TEXT NOT NULL,
   CLOSE_TIME TEXT NOT NULL
);
"""


def _write_database(
      path: Path,
      rows: list[ ZooHoursRow ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      """   INSERT INTO ZooHours (
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            ) VALUES ( ?, ?, ?, ?, ? )
      """,
      [
         ( day.isoformat(), early, open_time, last_admission, close )
         for day, early, open_time, last_admission, close in rows
      ],
   )
   connection.commit()
   connection.close()


def _page(
      range_line: str,
      daily: str = 'Daily 9:30am - 4:30pm*',
      footnote: str = '*Last admission 1 hour before closing.',
      exceptions: list[ str ] | None = None ) -> str:
   extra = [] if exceptions == None else exceptions
   body = '<br />'.join( [ f'<strong>{ range_line }</strong>', daily, footnote, *extra ] )
   return f'<div id="currenthours"></div><p class="centered">{ body }</p>'


def _install_page( monkeypatch: pytest.MonkeyPatch, page: str ) -> None:
   def fetch_text( url: str ) -> str:
      return page

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      today: date,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   result = zoo_hours_checker.check_lists( database, today )
   return CheckResult( result, capsys.readouterr().out )


def _hours_on( hours: list[ ZooHours ], day: date ) -> ZooHours:
   return next( item for item in hours if item.date == day.isoformat() )


def _stored( path: Path ) -> list[ ZooHoursRecord ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      """   SELECT
               OPERATING_DATE,
               EARLY_ADMISSION_TIME,
               OPEN_TIME,
               LAST_ADMISSION_TIME,
               CLOSE_TIME
            FROM ZooHours
            ORDER BY OPERATING_DATE
      """
   ).fetchall()
   connection.close()
   return [
      ZooHoursRecord(
         operating_date=row[ 0 ],
         early_admission_time=row[ 1 ],
         open_time=row[ 2 ],
         last_admission_time=row[ 3 ],
         close_time=row[ 4 ],
      )
      for row in rows
   ]


def _row(
      day: date,
      clocks: ZooHoursClocks ) -> ZooHoursRecord:
   early, open_time, last_admission, close = clocks
   return ZooHoursRecord(
      operating_date=day.isoformat(),
      early_admission_time=early,
      open_time=open_time,
      last_admission_time=last_admission,
      close_time=close,
   )


def Test_Parse_TestPublishedParagraph_ExpectChristmasOverride() -> None:
   page = (
      '<div id="currenthours"></div>'
      f'<p class="centered"><strong style="font-weight:900;">Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }</strong><br />'
      'Daily&nbsp;9:30am - 4:30pm*<br />'
      '*Last admission 1 hour before closing.<br />'
      '🎅Friday, December 25 11:00am - 4:00pm*</p>'
   )

   hours = ZooHoursPage.parse( page, TODAY )
   today_hours = _hours_on( hours, TODAY )
   christmas = _hours_on( hours, date( 2026, 12, 25 ) )
   last_day = _hours_on( hours, date( 2027, 3, 12 ) )
   dates = { item.date for item in hours }

   assert today_hours.early_admission_time == None
   assert today_hours.open_time == TIME_09_30
   assert today_hours.last_admission_time == TIME_15_30
   assert today_hours.close_time == TIME_16_30
   assert christmas.open_time == TIME_11_00
   assert christmas.last_admission_time == TIME_15_00
   assert christmas.close_time == TIME_16_00
   assert last_day.open_time == TIME_09_30
   assert date( 2026, 11, 2 ).isoformat() not in dates
   assert date( 2027, 3, 13 ).isoformat() not in dates


def Test_CheckLists_TestMatchingHours_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         ZooHoursRow( TODAY, *WINTER ),
         ZooHoursRow( date( 2026, 11, 4 ), *WINTER ),
         ZooHoursRow( date( 2026, 11, 2 ), None, TIME_11_00, TIME_14_00, TIME_15_00 ),
      ],
   )
   _install_page( monkeypatch, _page( f'Now Through - { DateValues.format_display_weekday( date( 2026, 11, 4 ) ) }' ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output
   assert DateValues.date_key_string( date( 2026, 11, 2 ) ) not in output
   assert _stored( database ) == [
      _row( date( 2026, 11, 2 ), ZooHoursClocks( None, TIME_11_00, TIME_14_00, TIME_15_00 ) ),
      _row( TODAY, WINTER ),
      _row( date( 2026, 11, 4 ), WINTER ),
   ]


def Test_CheckLists_TestWebsiteOnly_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ ZooHoursRow( TODAY, *WINTER ) ] )
   _install_page( monkeypatch, _page( f'Now Through - { DateValues.format_display_weekday( date( 2026, 11, 6 ) ) }' ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.websiteOnly', 1 ) in output
   assert f'  { DateValues.date_key_string( date( 2026, 11, 4 ) ) } to { DateValues.date_key_string( date( 2026, 11, 6 ) ) } (3 days): open { TIME_9_30_AM }, last admission { TIME_3_30_PM }, close { TIME_4_30_PM }' in output
   assert CheckReport.text( 'checks.setHours' ) in output
   assert CheckReport.category_line( 'checks.differentHours', 0 ) in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output
   assert _stored( database ) == [
      _row( TODAY, WINTER ),
      _row( date( 2026, 11, 4 ), WINTER ),
      _row( date( 2026, 11, 5 ), WINTER ),
      _row( date( 2026, 11, 6 ), WINTER ),
   ]


def Test_CheckLists_TestAppOnly_ExpectAppMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         ZooHoursRow( TODAY, *WINTER ),
         ZooHoursRow( date( 2026, 11, 4 ), None, TIME_09_30, DateValues.time_key_string( time( 17, 0 ) ), DateValues.time_key_string( time( 18, 0 ) ) ),
      ],
   )
   _install_page( monkeypatch, _page( NOW_THROUGH_TUESDAY_NOVEMBER_3_2026 ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.appOnly', 1 ) in output
   assert f'  { DateValues.date_key_string( date( 2026, 11, 4 ) ) }: open { TIME_9_30_AM }, last admission { TIME_5_00_PM }, close { TIME_6_00_PM }' in output
   assert CheckReport.text( 'checks.removedHours' ) in output
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.differentHours', 0 ) in output
   assert _stored( database ) == [ _row( TODAY, WINTER ) ]


def Test_CheckLists_TestDifferentHours_ExpectUpdated(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ ZooHoursRow( TODAY, DateValues.time_key_string( time( 9, 0 ) ), TIME_09_30, TIME_15_30, TIME_16_30 ) ] )
   _install_page( monkeypatch, _page( NOW_THROUGH_TUESDAY_NOVEMBER_3_2026 ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.differentHours', 1 ) in output
   assert f'  { DateValues.date_key_string( date( 2026, 11, 3 ) ) }\n' in output
   assert (
      CheckReport.text( 'checks.appSchedule' )
      + f'early admission { TIME_9_00_AM }, open { TIME_9_30_AM }, last admission { TIME_3_30_PM }, close { TIME_4_30_PM }'
   ) in output
   assert (
      CheckReport.text( 'checks.websiteSchedule' )
      + f'open { TIME_9_30_AM }, last admission { TIME_3_30_PM }, close { TIME_4_30_PM }'
   ) in output
   assert CheckReport.text( 'checks.updatedHours' ) in output
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output
   assert _stored( database ) == [ _row( TODAY, WINTER ) ]


def Test_CheckLists_TestChristmasException_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         ZooHoursRow( date( 2026, 12, 24 ), *WINTER ),
         ZooHoursRow( date( 2026, 12, 25 ), *CHRISTMAS ),
         ZooHoursRow( date( 2026, 12, 26 ), *WINTER ),
      ],
   )
   _install_page(
      monkeypatch,
      _page(
         f'{ DateValues.format_display_weekday( date( 2026, 12, 24 ) ) } Through { DateValues.format_display_weekday( date( 2026, 12, 26 ) ) }',
         exceptions=[ '🎅Friday, December 25 11:00am - 4:00pm*' ],
      ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert DateValues.date_key_string( date( 2026, 12, 25 ) ) not in output


def Test_CheckLists_TestMissingHours_ExpectError(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [] )
   _install_page( monkeypatch, '<div id="directions">Parking</div>' )

   with pytest.raises( RuntimeError, match='The plan page has no hours list.' ):
      zoo_hours_checker.check_lists( database, TODAY )


def Test_CheckLists_TestExceptionOutsideRange_ExpectSkipped(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [] )
   _install_page(
      monkeypatch,
      _page(
         NOW_THROUGH_TUESDAY_NOVEMBER_3_2026,
         exceptions=[ 'Friday, December 25 11:00am - 4:00pm' ],
      ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.websiteOnly', 1 ) in output
   assert _stored( database ) == [ _row( TODAY, WINTER ) ]


def Test_Parse_TestPastChristmasException_ExpectDailyHours() -> None:
   hours = ZooHoursPage.parse(
      _page(
         f'Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }',
         exceptions=[ '🎅Friday, December 25 11:00am - 4:00pm' ],
      ),
      date( 2026, 12, 26 ),
   )

   assert hours[ 0 ].date == DateValues.date_key_string( date( 2026, 12, 26 ) )
   assert hours[ -1 ].date == DateValues.date_key_string( date( 2027, 3, 12 ) )
   assert all( item.open_time == TIME_09_30 for item in hours )


def Test_Parse_TestPastChristmasExceptionWithYear_ExpectDailyHours() -> None:
   hours = ZooHoursPage.parse(
      _page(
         f'Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }',
         exceptions=[ f'{ DateValues.format_display_weekday( date( 2026, 12, 25 ) ) }, 2026 11:00am - 4:00pm' ],
      ),
      date( 2026, 12, 26 ),
   )

   assert all( item.open_time == TIME_09_30 for item in hours )


def Test_Parse_TestPastChristmasExceptionInJanuary_ExpectDailyHours() -> None:
   hours = ZooHoursPage.parse(
      _page(
         f'Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }',
         exceptions=[ 'December 25 11:00am - 4:00pm' ],
      ),
      date( 2027, 1, 2 ),
   )

   assert hours[ 0 ].date == DateValues.date_key_string( date( 2027, 1, 2 ) )
   assert all( item.open_time == TIME_09_30 for item in hours )


def Test_Parse_TestExceptionAfterRangeEnd_ExpectDailyHours() -> None:
   hours = ZooHoursPage.parse(
      _page(
         f'Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }',
         exceptions=[ 'Saturday, March 20 11:00am - 4:00pm' ],
      ),
      date( 2026, 12, 26 ),
   )

   assert all( item.open_time == TIME_09_30 for item in hours )


def Test_Parse_TestNewYearExceptionAcrossYearBoundary_ExpectOverride() -> None:
   hours = ZooHoursPage.parse(
      _page(
         f'Now Through - { DateValues.format_display_weekday( date( 2027, 3, 12 ) ) }',
         exceptions=[ 'Friday, January 1 11:00am - 4:00pm' ],
      ),
      date( 2026, 12, 26 ),
   )

   assert _hours_on( hours, date( 2027, 1, 1 ) ).open_time == TIME_11_00
   assert _hours_on( hours, date( 2026, 12, 26 ) ).open_time == TIME_09_30
