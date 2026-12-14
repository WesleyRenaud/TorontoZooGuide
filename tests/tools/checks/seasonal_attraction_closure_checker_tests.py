from __future__ import annotations

from datetime import date
from datetime import timedelta
from pathlib import Path
import sqlite3
from typing import NamedTuple

import pytest

from api.shared.date_values import DateValues
from tools.checks.check_report import CheckReport
from tools.checks.seasonal_attraction_closure_checker import SeasonalAttractionClosureChecker as CHECKER
from tools.checks.website_page import WebsitePage

CLOSED_FOR_THE_SEASON = 'Closed For The Season'
CLOSED_FOR_THE_SEASON_2 = 'Closed for the Season'
DATE_2026_11_08 = DateValues.date_key_string( date( 2026, 11, 8 ) )
DATE_2027_04_30 = DateValues.date_key_string( date( 2027, 4, 30 ) )
DATE_2027_05_08 = DateValues.date_key_string( date( 2027, 5, 8 ) )
DATE_2027_05_20 = DateValues.date_key_string( date( 2027, 5, 20 ) )
DISCOVERY_ZONE = 'Discovery Zone'
FACE_PAINTING_BODY_ART_AND_HENNA = 'Face Painting, Body Art, and Henna!'
MAY_8_2027 = DateValues.display_date_string( date( 2027, 5, 8 ) )
OPEN_DAILY = 'Open Daily'
SPLASH_ISLAND = 'Splash island'

class AttractionLink( NamedTuple ):
   name: str
   link: str


class SeasonWindow( NamedTuple ):
   name: str
   start: str | None
   end: str | None


class SeasonCurve( NamedTuple ):
   scheduled_date: date
   yesterday_value: float
   today_value: float


class PageCard( NamedTuple ):
   href: str
   title: str
   status: str


class SeasonClosure( NamedTuple ):
   is_closed: int
   closed_start: str | None
   closed_end: str | None
   closed_for_season: int


class CheckResult( NamedTuple ):
   code: int
   output: str


SPLASH = 'Splash Island'
CLIMB = 'Gorilla Climb Ropes Course'
FRONT_GATES = 'Face Painting, Caricatures and Henna! - Front Gates'
TUNDRA = 'Face Painting, Caricatures and Henna! - Tundra Trek'
KANGAROO = 'Kangaroo Walk-Thru'
FACE_PAINTING_LINK = 'https://www.torontozoo.com/tz/facepainting'
TODAY = date( 2026, 11, 2 )
UNTIL_MONTHS = {
   SPLASH: 4,
   CLIMB: 3,
   FRONT_GATES: 3,
   TUNDRA: 3,
   KANGAROO: 4,
}
SCHEMA = """
CREATE TABLE Attraction (
   NAME      TEXT NOT NULL,
   INFO_LINK TEXT NOT NULL,
   CLOSED_FOR_SEASON_UNTIL_MONTH INTEGER,
   PRIMARY KEY ( NAME )
);

CREATE TABLE AttractionStatus (
   ATTRACTION         TEXT NOT NULL,
   IS_CLOSED          BOOL NOT NULL,
   CLOSED_MESSAGE     TEXT,
   CLOSED_START       DATE,
   CLOSED_END         DATE,
   CLOSED_FOR_SEASON  BOOL NOT NULL,
   PRIMARY KEY ( ATTRACTION )
);

CREATE TABLE AnimalDaySeasonalViewabilityMultiplier (
   SPECIES  TEXT NOT NULL,
   EXHIBIT  TEXT NOT NULL,
   MONTH    INTEGER NOT NULL,
   DAY      INTEGER NOT NULL,
   VALUE    FLOAT NOT NULL
);
"""




def _write_database(
      path: Path,
      attractions: list[ AttractionLink ],
      closed_for_season: list[ SeasonWindow ],
      curves: list[ SeasonCurve ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Attraction ( NAME, INFO_LINK, CLOSED_FOR_SEASON_UNTIL_MONTH ) VALUES ( ?, ?, ? )',
      [
         ( name, link, UNTIL_MONTHS.get( name ) )
         for name, link in attractions
      ],
   )

   for name, start, end in closed_for_season:
      connection.execute(
         """   INSERT INTO AttractionStatus (
                  ATTRACTION,
                  IS_CLOSED,
                  CLOSED_START,
                  CLOSED_END,
                  CLOSED_FOR_SEASON
               ) VALUES ( ?, 1, ?, ?, 1 )
         """,
         ( name, start, end ),
      )

   for scheduled_date, yesterday_value, today_value in curves:
      yesterday = scheduled_date - timedelta( days=1 )
      connection.execute(
         """   INSERT INTO AnimalDaySeasonalViewabilityMultiplier (
                  SPECIES,
                  EXHIBIT,
                  MONTH,
                  DAY,
                  VALUE
               ) VALUES ( ?, ?, ?, ?, ? )
         """,
         ( SPLASH, DISCOVERY_ZONE, yesterday.month, yesterday.day, yesterday_value ),
      )
      connection.execute(
         """   INSERT INTO AnimalDaySeasonalViewabilityMultiplier (
                  SPECIES,
                  EXHIBIT,
                  MONTH,
                  DAY,
                  VALUE
               ) VALUES ( ?, ?, ?, ?, ? )
         """,
         ( SPLASH, DISCOVERY_ZONE, scheduled_date.month, scheduled_date.day, today_value ),
      )

   connection.commit()
   connection.close()


def _page( cards: list[ PageCard ] ) -> str:
   parts = []

   for href, title, status in cards:
      parts.append(
         f'<a class="col3" href="{ href }">'
         f'<div class="col3title">{ title }</div>'
         f'<span class="opentxt">{ status }</span>'
         '</a>'
      )

   return ''.join( parts )


def _install_page( monkeypatch: pytest.MonkeyPatch, page: str ) -> None:
   def fetch_text( url: str ) -> str:
      return page

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      today: date,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   CheckReport.reset_fixed_count()
   result = CHECKER.check_schedules( database, today )
   return CheckResult( result, capsys.readouterr().out )


def _season_row( database: Path, name: str ) -> SeasonClosure | None:
   connection = sqlite3.connect( database )
   row = connection.execute(
      """   SELECT
               IS_CLOSED,
               CLOSED_START,
               CLOSED_END,
               CLOSED_FOR_SEASON
            FROM AttractionStatus
            WHERE ATTRACTION = ?
      """,
      ( name, ),
   ).fetchone()
   connection.close()

   if row == None:
      return None

   return SeasonClosure( row[ 0 ], row[ 1 ], row[ 2 ], row[ 3 ] )


def Test_CheckSchedules_TestRampDownWebsiteOnly_ExpectClosedForSeason(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ),
         PageCard( '/tz/kangaroo', KANGAROO, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { SPLASH }' in output
   assert 'images/details/attractions/splash-island.png' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, TODAY.isoformat(), DATE_2027_04_30, 1 )
   assert KANGAROO not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestMayWebsiteClosed_ExpectClosedForOneWeek(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   may = date( 2027, 5, 1 )
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [],
      [ SeasonCurve( may, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, may, capsys )

   assert result == 0
   assert f'  { SPLASH }' in output
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) in output
   assert MAY_8_2027 in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) not in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, may.isoformat(), DATE_2027_05_08, 1 )
   assert CheckReport.category_line( 'checks.closedForSeasonReturningSoon', 1 ) in output


def Test_CheckSchedules_TestApril30SeasonEnd_ExpectExtendedOneWeek(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   april = date( 2027, 4, 30 )
   start = DATE_2026_11_08
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [ SeasonWindow( SPLASH, start, april.isoformat() ) ],
      [ SeasonCurve( april, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, april, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) in output
   assert MAY_8_2027 in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, start, DATE_2027_05_08, 1 )
   assert CheckReport.category_line( 'checks.closedForSeasonReturningSoon', 1 ) in output


def Test_CheckSchedules_TestMayAfterMissedApril30_ExpectSameWeek(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   may = date( 2027, 5, 1 )
   start = DATE_2026_11_08
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [ SeasonWindow( SPLASH, start, DATE_2027_04_30 ) ],
      [ SeasonCurve( may, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, may, capsys )

   assert result == 0
   assert MAY_8_2027 in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, start, DATE_2027_05_08, 1 )


def Test_CheckSchedules_TestClosedWithinAWeek_ExpectExtendedOneWeek(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   april = date( 2027, 4, 30 )
   end = date( 2027, 5, 4 )
   start = DATE_2026_11_08
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [ SeasonWindow( SPLASH, start, end.isoformat() ) ],
      [ SeasonCurve( april, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, april, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) in output
   assert DateValues.display_date_string( date( 2027, 5, 12 ) ) in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, start, DateValues.date_key_string( date( 2027, 5, 12 ) ), 1 )
   assert CheckReport.category_line( 'checks.closedForSeasonReturningSoon', 1 ) in output


def Test_CheckSchedules_TestClosedPastTomorrow_ExpectUnchanged(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   april = date( 2027, 4, 30 )
   start = DATE_2026_11_08
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [ SeasonWindow( SPLASH, start, DATE_2027_05_20 ) ],
      [ SeasonCurve( april, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, april, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) not in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, start, DATE_2027_05_20, 1 )
   assert CheckReport.category_line( 'checks.closedForSeasonReturningSoon', 0 ) in output


def Test_CheckSchedules_TestAllowedWebsiteOnlyAttraction_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/kidszoo', 'Kids&nbsp;Zoo', CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert 'Kids Zoo' not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output


def Test_CheckSchedules_TestUnmatchedWebsiteTitle_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/carousel', 'Carousel', CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert '  Carousel' in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output


def Test_CheckSchedules_TestSharedLink_ExpectBothLocationsCovered(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( FRONT_GATES, FACE_PAINTING_LINK ),
         AttractionLink( TUNDRA, FACE_PAINTING_LINK ),
      ],
      [
         SeasonWindow( FRONT_GATES, TODAY.isoformat(), None ),
         SeasonWindow( TUNDRA, TODAY.isoformat(), None ),
      ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard(
            '/tz/facepainting',
            FACE_PAINTING_BODY_ART_AND_HENNA,
            CLOSED_FOR_THE_SEASON_2,
         ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert FRONT_GATES not in output
   assert TUNDRA not in output


def Test_CheckSchedules_TestSharedLinkOneLocation_ExpectClosedForSeason(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( FRONT_GATES, FACE_PAINTING_LINK ),
         AttractionLink( TUNDRA, FACE_PAINTING_LINK ),
      ],
      [ SeasonWindow( FRONT_GATES, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard(
            '/tz/facepainting',
            FACE_PAINTING_BODY_ART_AND_HENNA,
            CLOSED_FOR_THE_SEASON_2,
         ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { TUNDRA }' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert _season_row( database, TUNDRA ) == SeasonClosure( 1, TODAY.isoformat(), DateValues.date_key_string( date( 2027, 3, 31 ) ), 1 )
   assert FRONT_GATES not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output


def Test_CheckSchedules_TestRampDownAppOnly_ExpectOpenedAndClosed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   ended = TODAY - timedelta( days=1 )
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( KANGAROO, 'https://www.torontozoo.com/tz/kangaroo' ),
         AttractionLink( CLIMB, 'https://www.torontozoo.com/tz/gorillaclimb' ),
      ],
      [
         SeasonWindow( KANGAROO, TODAY.isoformat(), None ),
         SeasonWindow( CLIMB, ended.isoformat(), ended.isoformat() ),
      ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH, CLOSED_FOR_THE_SEASON ),
         PageCard( '/tz/kangaroo', KANGAROO, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { SPLASH }' in output
   assert f'  { KANGAROO }' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert _season_row( database, SPLASH ) == SeasonClosure( 1, TODAY.isoformat(), DATE_2027_04_30, 1 )
   assert _season_row( database, KANGAROO ) == None
   assert CLIMB not in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output


def Test_CheckSchedules_TestOpenThroughPastDate_ExpectWebsiteSeason(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ AttractionLink( KANGAROO, 'https://www.torontozoo.com/tz/kangaroo' ) ],
      [ SeasonWindow( KANGAROO, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/kangaroo', KANGAROO, 'Open Weekends Through October 31st' ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert KANGAROO not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestOpenThroughToday_ExpectOpenedForSeason(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   through_today = date( 2026, 10, 31 )
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ AttractionLink( KANGAROO, 'https://www.torontozoo.com/tz/kangaroo' ) ],
      [ SeasonWindow( KANGAROO, through_today.isoformat(), None ) ],
      [ SeasonCurve( through_today, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/kangaroo', KANGAROO, 'Open Weekends Through October 31' ),
      ] ),
   )

   result, output = _check( database, through_today, capsys )

   assert result == 0
   assert f'  { KANGAROO }' in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert _season_row( database, KANGAROO ) == None
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output


def Test_CheckSchedules_TestRampDownMatch_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ],
      [ SeasonWindow( SPLASH, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH_ISLAND, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestDifferentAttractionsClosed_ExpectBothCorrected(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( KANGAROO, 'https://www.torontozoo.com/tz/kangaroo' ),
      ],
      [ SeasonWindow( SPLASH, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 0.5, 1.0 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/kangaroo', KANGAROO, CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { SPLASH }' in output
   assert f'  { KANGAROO }' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert _season_row( database, KANGAROO ) == SeasonClosure( 1, TODAY.isoformat(), DATE_2027_04_30, 1 )
   assert _season_row( database, SPLASH ) == None
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output


def Test_CheckSchedules_TestNoUntilMonth_ExpectCrash(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   carousel = 'Conservation Carousel'
   _write_database(
      database,
      [ AttractionLink( carousel, 'https://www.torontozoo.com/tz/carousel' ) ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/carousel', carousel, CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   with pytest.raises( TypeError ):
      CHECKER.check_schedules( database, TODAY )
