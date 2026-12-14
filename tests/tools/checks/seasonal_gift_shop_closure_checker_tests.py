from __future__ import annotations

from datetime import date
from datetime import timedelta
from pathlib import Path
import sqlite3
from typing import NamedTuple

import pytest

from api.shared.date_values import DateValues
from tools.checks.check_report import CheckReport
from tools.checks.seasonal_gift_shop_closure_checker import SeasonalGiftShopClosureChecker as CHECKER
from tools.checks.website_page import WebsitePage

CLOSED_FOR_THE_SEASON = 'Closed For The Season'
CLOSED_FOR_THE_SEASON_2 = 'Closed for the Season'
DATE_2027_03_31 = DateValues.date_key_string( date( 2027, 3, 31 ) )
DISCOVERY_ZONE = 'Discovery Zone'
DISCOVERY_ZONE_2 = '  Discovery Zone'
OPEN_DAILY = 'Open Daily'
SAVANNA_SHOP = 'Savanna shop'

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


ZOOTIQUE = 'Zootique'
KIOSK = 'Savanna Shop'
OUTPOST = 'Eurasia Wilds Outpost'
TODAY = date( 2026, 11, 2 )
RAMP_UP = date( 2026, 3, 15 )
STEADY = date( 2026, 7, 15 )
APRIL = date( 2027, 4, 30 )
UNTIL_MONTHS = {
   KIOSK: 3,
   OUTPOST: 3,
}
SCHEMA = """
CREATE TABLE GiftShop (
   NAME TEXT NOT NULL,
   CLOSED_FOR_SEASON_UNTIL_MONTH INTEGER,
   PRIMARY KEY ( NAME )
);

CREATE TABLE GiftShopStatus (
   GIFT_SHOP          TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED          BOOL NOT NULL,
   CLOSED_MESSAGE     TEXT,
   CLOSED_START       DATE,
   CLOSED_END         DATE,
   CLOSED_FOR_SEASON  BOOL NOT NULL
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
      gift_shops: list[ str ],
      closed_for_season: list[ SeasonWindow ],
      curves: list[ SeasonCurve ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO GiftShop ( NAME, CLOSED_FOR_SEASON_UNTIL_MONTH ) VALUES ( ?, ? )',
      [
         ( name, UNTIL_MONTHS.get( name ) )
         for name in gift_shops
      ],
   )

   for name, start, end in closed_for_season:
      connection.execute(
         """   INSERT INTO GiftShopStatus (
                  GIFT_SHOP,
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
         ( ZOOTIQUE, 'Africa', yesterday.month, yesterday.day, yesterday_value ),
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
         ( ZOOTIQUE, 'Africa', scheduled_date.month, scheduled_date.day, today_value ),
      )

   connection.commit()
   connection.close()


def _page( cards: list[ PageCard ] ) -> str:
   parts = []

   for href, title, status in cards:
      hours = '<strong>(Hours subject to change)</strong>'
      body = (
         f'<strong>{ title }</strong>'
         f'<span class="opentxt">{ status }</span>'
         f'{ hours }'
      )

      if href == '':
         parts.append( f'<div class="col3">{ body }</div>' )
         continue

      parts.append( f'<a class="col3" href="{ href }">{ body }</a>' )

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
            FROM GiftShopStatus
            WHERE GIFT_SHOP = ?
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
      [ KIOSK ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '', SAVANNA_SHOP, CLOSED_FOR_THE_SEASON ),
         PageCard( '', ZOOTIQUE, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { KIOSK }' in output
   assert 'images/details/gift-shops/savanna-shop.png' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert DateValues.display_date_string( date( 2027, 3, 31 ) ) in output
   assert _season_row( database, KIOSK ) == SeasonClosure( 1, TODAY.isoformat(), DATE_2027_03_31, 1 )
   assert ZOOTIQUE not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestCardWithoutLink_ExpectUnmatchedReported(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK ],
      [ SeasonWindow( KIOSK, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '', KIOSK, CLOSED_FOR_THE_SEASON_2 ),
         PageCard( '/retail/discovery', DISCOVERY_ZONE, CLOSED_FOR_THE_SEASON_2 ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert KIOSK not in output
   assert DISCOVERY_ZONE_2 in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestCommentedClosedCard_ExpectIgnored(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK, ZOOTIQUE ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      (
         '<div class="col3">'
         f'<strong>{ ZOOTIQUE }</strong>'
         '<span class="opentxt">Open Daily</span>'
         '</div>'
         '<!--hr />'
         '<div class="col3">'
         f'<strong>{ KIOSK }</strong>'
         '<span class="opentxt">Closed for the Season</span>'
         '</div-->'
      ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert KIOSK not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestUnknownWebsiteCard_ExpectReported(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ ZOOTIQUE ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', DISCOVERY_ZONE, CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert DISCOVERY_ZONE_2 in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 1 ) in output


def Test_CheckSchedules_TestRampDownAppOnly_ExpectOpenedAndClosed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   ended = TODAY - timedelta( days=1 )
   _write_database(
      database,
      [ KIOSK, OUTPOST, ZOOTIQUE ],
      [
         SeasonWindow( OUTPOST, TODAY.isoformat(), None ),
         SeasonWindow( ZOOTIQUE, None, ended.isoformat() ),
      ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '', KIOSK, CLOSED_FOR_THE_SEASON ),
         PageCard( '', ZOOTIQUE, OPEN_DAILY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { KIOSK }' in output
   assert f'  { OUTPOST }' in output
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert _season_row( database, KIOSK ) == SeasonClosure( 1, TODAY.isoformat(), DATE_2027_03_31, 1 )
   assert _season_row( database, OUTPOST ) == None
   assert ZOOTIQUE not in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output


def Test_CheckSchedules_TestOpenThroughPastDate_ExpectWebsiteSeason(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK ],
      [ SeasonWindow( KIOSK, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '', KIOSK, 'Open Weekends Through October 31st' ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert KIOSK not in output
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
      [ KIOSK ],
      [ SeasonWindow( KIOSK, through_today.isoformat(), None ) ],
      [ SeasonCurve( through_today, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '', KIOSK, 'Open Weekends Through October 31' ),
      ] ),
   )

   result, output = _check( database, through_today, capsys )

   assert result == 0
   assert f'  { KIOSK }' in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert _season_row( database, KIOSK ) == None
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output


def Test_CheckSchedules_TestRampDownMatch_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK ],
      [ SeasonWindow( KIOSK, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', SAVANNA_SHOP, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestDifferentGiftShopsClosed_ExpectBothCorrected(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK, ZOOTIQUE ],
      [ SeasonWindow( KIOSK, RAMP_UP.isoformat(), None ) ],
      [ SeasonCurve( RAMP_UP, 0.5, 1.0 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', ZOOTIQUE, CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   result, output = _check( database, RAMP_UP, capsys )

   assert result == 0
   assert f'  { KIOSK }' in output
   assert f'  { ZOOTIQUE } · Front Courtyard' in output
   assert CheckReport.text( 'checks.setOpenForSeason' ) in output
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) in output
   assert DateValues.display_date_string( date( 2026, 3, 22 ) ) in output
   assert _season_row( database, KIOSK ) == None
   assert _season_row( database, ZOOTIQUE ) == SeasonClosure( 1, RAMP_UP.isoformat(), DateValues.date_key_string( date( 2026, 3, 22 ) ), 1 )
   assert CheckReport.category_line( 'checks.closedForSeasonReturningSoon', 1 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 1 ) in output


def Test_CheckSchedules_TestClosedOnSteadyDate_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ KIOSK ],
      [ SeasonWindow( KIOSK, STEADY.isoformat(), None ) ],
      [ SeasonCurve( STEADY, 1.0, 1.0 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', KIOSK, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, STEADY, capsys )

   assert result == 0
   assert KIOSK not in output
   assert CheckReport.category_line( 'checks.closedForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.closedForSeasonAppOnly', 0 ) in output


def Test_CheckSchedules_TestSeasonEndToday_ExpectExtendedOneWeek(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   start = DateValues.date_key_string( date( 2026, 11, 8 ) )
   _write_database(
      database,
      [ KIOSK ],
      [ SeasonWindow( KIOSK, start, APRIL.isoformat() ) ],
      [ SeasonCurve( APRIL, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', KIOSK, CLOSED_FOR_THE_SEASON ) ] ),
   )

   result, output = _check( database, APRIL, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.extendedClosedForSeasonThrough' ) in output
   assert DateValues.display_date_string( date( 2027, 5, 8 ) ) in output
   assert _season_row( database, KIOSK ) == SeasonClosure( 1, start, DateValues.date_key_string( date( 2027, 5, 8 ) ), 1 )


def Test_CheckSchedules_TestNoUntilMonth_ExpectCrash(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ ZOOTIQUE ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '', ZOOTIQUE, CLOSED_FOR_THE_SEASON_2 ) ] ),
   )

   with pytest.raises( TypeError ):
      CHECKER.check_schedules( database, TODAY )
