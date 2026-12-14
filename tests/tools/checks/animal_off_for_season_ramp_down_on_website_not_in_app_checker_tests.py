from __future__ import annotations

from datetime import date
from datetime import timedelta
from pathlib import Path
import sqlite3
from typing import NamedTuple

import pytest

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.animal_off_for_season_ramp_down_on_website_not_in_app_checker import AnimalOffForSeasonRampDownOnWebsiteNotInAppChecker as CHECKER
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

AFRICA_SAVANNA = 'Africa Savanna'
APRIL_30_2027 = DateValues.display_date_string( date( 2027, 4, 30 ) )
HARRIS_S_HAWK = "Harris's hawk"
KIDS_ZOO = 'Kids Zoo'
MARABOU_STORK = 'Marabou stork'
NOVEMBER_2_2026 = DateValues.display_date_string( date( 2026, 11, 2 ) )

class OffSeasonAnimal( NamedTuple ):
   species: str
   exhibit: str
   scope: str | None


class SeasonCurve( NamedTuple ):
   scheduled_date: date
   yesterday_value: float
   today_value: float


class SeasonClosure( NamedTuple ):
   species: str
   start: str | None
   end: str | None
   closed: bool


class CheckResult( NamedTuple ):
   code: int
   output: str


STORK = 'Marabou Stork'
TORTOISE = 'African Spurred Tortoise'
HAWK = "Harris's Hawk"
TODAY = date( 2026, 11, 2 )
STEADY = date( 2026, 7, 15 )
SCHEMA = """
CREATE TABLE Animal (
   SPECIES TEXT NOT NULL,
   PRIMARY KEY ( SPECIES )
);

CREATE TABLE AnimalStatus (
   SPECIES                 TEXT NOT NULL,
   EXHIBIT                 TEXT NOT NULL,
   IS_OFF_DISPLAY          BOOL NOT NULL,
   VIEWING_SCOPE           TEXT NOT NULL,
   OFF_DISPLAY_MESSAGE     TEXT,
   OFF_DISPLAY_START       DATE,
   OFF_DISPLAY_END         DATE,
   OFF_DISPLAY_FOR_SEASON  BOOL NOT NULL,
   CLOSURE_UPDATE_TITLE    TEXT,
   CLOSURE_UPDATE_START    DATE
);

CREATE TABLE AnimalDaySeasonalViewabilityMultiplier (
   SPECIES  TEXT NOT NULL,
   EXHIBIT  TEXT NOT NULL,
   MONTH    INTEGER NOT NULL,
   DAY      INTEGER NOT NULL,
   VALUE    FLOAT NOT NULL
);

CREATE TABLE Exhibit (
   NAME TEXT NOT NULL,
   PRIMARY KEY ( NAME )
);

CREATE TABLE ExhibitStatus (
   EXHIBIT            TEXT NOT NULL,
   IS_CLOSED          BOOL NOT NULL,
   CLOSED_MESSAGE     TEXT,
   CLOSED_START       DATE,
   CLOSED_END         DATE,
   CLOSED_FOR_SEASON  BOOL NOT NULL
);

CREATE TABLE Enclosure (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL,
   OFF_DISPLAY_FOR_SEASON_UNTIL_MONTH INTEGER
);

CREATE TABLE EnclosureViewing (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL,
   NAME TEXT
);
"""




def _write_database(
      path: Path,
      species: list[ str ],
      off_season: list[ OffSeasonAnimal ],
      curves: list[ SeasonCurve ],
      closures: list[ SeasonClosure ] | None = None,
      home_exhibit: str = AFRICA_SAVANNA,
      until_month: int = 4 ) -> None:
   if closures == None:
      closures = []

   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Animal ( SPECIES ) VALUES ( ? )',
      [ ( name, ) for name in species ],
   )
   connection.executemany(
      """   INSERT INTO Enclosure (
               SPECIES,
               EXHIBIT,
               OFF_DISPLAY_FOR_SEASON_UNTIL_MONTH
            )
            VALUES ( ?, ?, ? )
      """,
      [ ( name, home_exhibit, until_month ) for name in species ],
   )
   connection.executemany(
      """   INSERT INTO EnclosureViewing (
               SPECIES,
               EXHIBIT,
               NAME
            )
            VALUES ( ?, ?, ? )
      """,
      [ ( name, home_exhibit, None ) for name in species ],
   )

   for name, start, end in off_season:
      connection.execute(
         """   INSERT INTO AnimalStatus (
                  SPECIES,
                  EXHIBIT,
                  IS_OFF_DISPLAY,
                  VIEWING_SCOPE,
                  OFF_DISPLAY_START,
                  OFF_DISPLAY_END,
                  OFF_DISPLAY_FOR_SEASON
               ) VALUES ( ?, ?, 1, ?, ?, ?, 1 )
         """,
         ( name, AFRICA_SAVANNA, name, start, end ),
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
         ( STORK, AFRICA_SAVANNA, yesterday.month, yesterday.day, yesterday_value ),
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
         ( STORK, AFRICA_SAVANNA, scheduled_date.month, scheduled_date.day, today_value ),
      )

   for exhibit, start, end, closed_for_season in closures:
      connection.execute(
         'INSERT INTO Exhibit ( NAME ) VALUES ( ? )',
         ( exhibit, ),
      )
      connection.execute(
         """   INSERT INTO ExhibitStatus (
                  EXHIBIT,
                  IS_CLOSED,
                  CLOSED_START,
                  CLOSED_END,
                  CLOSED_FOR_SEASON
               ) VALUES ( ?, 1, ?, ?, ? )
         """,
         ( exhibit, start, end, 1 if closed_for_season else 0 ),
      )

   connection.commit()
   connection.close()


def _page( animals: list[ str ], section: str = AFRICA_SAVANNA ) -> str:
   cards = []

   for name in animals:
      href = name.replace( ' ', '%20' )
      cards.append(
         f'<a href="/animals/{ href }">'
         '<span class="line2 status sseason">Off for the Season</span>'
         '</a>'
      )

   cards.append(
      '<a href="/animals/Brush-tailed%20bettong">'
      '<span class="line2 status notviewable">Temporarily Not Viewable</span>'
      '</a>'
   )
   return (
      '<h2>Animals Not Currently Viewable</h2>'
      f'<div class="atitle scrolling-title" id="{ section }">'
      + ''.join( cards )
      + '</div>'
   )


def _corrected( species: str, exhibit: str, start: str, end: str ) -> str:
   lines = [
      CheckReport.text( 'checks.categoryItem' )
      + AppStringProvider.format( 'format.middleDotPair', first=species, second=exhibit )
   ]
   photo = AnimalDetailImage.source( exhibit, species )

   if photo != '':
      lines.append( CheckReport.detail_item( CheckReport.text( 'checks.photo' ) + photo ) )

   lines.append( CheckReport.detail_item(
      CheckReport.text( 'checks.setOffDisplayForSeasonFrom' )
      + start
      + CheckReport.text( 'checks.dateThrough' )
      + end
      + CheckReport.text( 'checks.period' )
   ) )
   return '\n'.join( lines )


def _install_page( monkeypatch: pytest.MonkeyPatch, page: str ) -> None:
   def fetch_text( url: str ) -> str:
      return page

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      today: date,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   result = CHECKER.check_schedules( database, today )
   return CheckResult( result, capsys.readouterr().out )


def Test_CheckSchedules_TestRampDownWebsiteOnly_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ STORK, HAWK ], [], [ SeasonCurve( TODAY, 1.0, 0.5 ) ] )
   _install_page(
      monkeypatch,
      _page( [ MARABOU_STORK ] ).replace(
         '</div>',
         '<a href="/animals/Harris&#39;s%20hawk">'
         '<span class="line2 status sseason">Off for the Season</span></a></div>',
         1,
      ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert _corrected( STORK, AFRICA_SAVANNA, NOVEMBER_2_2026, APRIL_30_2027 ) in output
   assert _corrected( HAWK, AFRICA_SAVANNA, NOVEMBER_2_2026, APRIL_30_2027 ) in output
   assert '&#39;' not in output
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 2 ) in output
   assert CheckReport.category_line( 'checks.offForSeasonAppOnly', 0 ) not in output
   assert 'Brush-tailed bettong' not in output


def Test_CheckSchedules_TestMayanTempleWebsiteSection_ExpectVultureOffDisplay(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   vulture = 'Turkey Vulture'
   exhibit = 'Americas Outdoor Mayan Temple Ruins'
   _write_database(
      database,
      [ vulture ],
      [],
      [],
      home_exhibit=exhibit,
      until_month=3,
   )
   _install_page(
      monkeypatch,
      _page( [ 'Turkey vulture' ], 'Americas Outdoor &#183; Mayan Temple' ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert _corrected( vulture, exhibit, NOVEMBER_2_2026, DateValues.display_date_string( date( 2027, 3, 31 ) ) ) in output
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) in output


def Test_CheckSchedules_TestExhibitClosedForSeason_ExpectAnimalsCovered(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ HAWK ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
      [ SeasonClosure( KIDS_ZOO, TODAY.isoformat(), None, True ) ],
   )
   _install_page( monkeypatch, _page( [ HARRIS_S_HAWK ], KIDS_ZOO ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert HAWK not in output
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 0 ) in output


def Test_CheckSchedules_TestExhibitClosedNotForSeason_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ HAWK ],
      [],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
      [ SeasonClosure( KIDS_ZOO, TODAY.isoformat(), None, False ) ],
      home_exhibit=KIDS_ZOO,
   )
   _install_page( monkeypatch, _page( [ HARRIS_S_HAWK ], KIDS_ZOO ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert _corrected( HAWK, KIDS_ZOO, NOVEMBER_2_2026, APRIL_30_2027 ) in output
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) in output


def Test_CheckSchedules_TestWebsiteOnly_ExpectSavedUntilMonthEnd(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ 'Warthog' ], [], [ SeasonCurve( TODAY, 1.0, 0.5 ) ] )
   _install_page( monkeypatch, _page( [ 'Warthog' ] ) )

   result, output = _check( database, TODAY, capsys )

   connection = sqlite3.connect( database )
   row = connection.execute(
      """   SELECT
               IS_OFF_DISPLAY,
               OFF_DISPLAY_START,
               OFF_DISPLAY_END,
               OFF_DISPLAY_FOR_SEASON,
               VIEWING_SCOPE
            FROM AnimalStatus
            WHERE SPECIES = 'Warthog'
               AND EXHIBIT = 'Africa Savanna';
      """
   ).fetchone()
   connection.close()

   assert result == 0
   assert _corrected( 'Warthog', AFRICA_SAVANNA, NOVEMBER_2_2026, APRIL_30_2027 ) in output
   assert row == ( 1, TODAY.isoformat(), DateValues.date_key_string( date( 2027, 4, 30 ) ), 1, '' )


def Test_CheckSchedules_TestRampDownMatch_ExpectNoIssues(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ STORK ],
      [ OffSeasonAnimal( STORK, TODAY.isoformat(), None ) ],
      [ SeasonCurve( TODAY, 1.0, 0.5 ) ],
   )
   _install_page( monkeypatch, _page( [ MARABOU_STORK ] ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.offForSeasonAppOnly', 0 ) not in output


def Test_CheckSchedules_TestDifferentAnimalsOffDisplay_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ STORK, TORTOISE ],
      [ OffSeasonAnimal( STORK, TODAY.isoformat(), None ) ],
      [],
   )
   _install_page( monkeypatch, _page( [ TORTOISE ] ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert f'  { STORK }' not in output
   assert _corrected( TORTOISE, AFRICA_SAVANNA, NOVEMBER_2_2026, APRIL_30_2027 ) in output
   assert CheckReport.category_line( 'checks.offForSeasonWebsiteOnly', 1 ) in output
   assert CheckReport.category_line( 'checks.offForSeasonAppOnly', 1 ) not in output


def Test_CheckSchedules_TestAugust_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   today = date( 2026, 8, 1 )
   database = tmp_path / 'animals.db'
   _write_database( database, [ 'Zebra' ], [], [] )
   _install_page( monkeypatch, _page( [ 'Zebra' ] ) )

   result, output = _check( database, today, capsys )

   assert result == 0
   assert _corrected( 'Zebra', AFRICA_SAVANNA, DateValues.display_date_string( date( 2026, 8, 1 ) ), APRIL_30_2027 ) in output


def Test_CheckSchedules_TestJanuary_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   today = date( 2026, 1, 31 )
   database = tmp_path / 'animals.db'
   _write_database( database, [ 'Zebra' ], [], [] )
   _install_page( monkeypatch, _page( [ 'Zebra' ] ) )

   result, output = _check( database, today, capsys )

   assert result == 0
   assert _corrected( 'Zebra', AFRICA_SAVANNA, DateValues.display_date_string( date( 2026, 1, 31 ) ), DateValues.display_date_string( date( 2026, 4, 30 ) ) ) in output


def Test_CheckSchedules_TestMarchZebraComingOnDisplay_ExpectNotCompared(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   today = date( 2026, 3, 15 )
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ 'Zebra', STORK ],
      [ OffSeasonAnimal( STORK, today.isoformat(), None ) ],
      [],
   )

   def fetch_text( url: str ) -> str:
      raise AssertionError( 'fetch_text' )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )

   result, output = _check( database, today, capsys )

   connection = sqlite3.connect( database )
   rows = connection.execute( 'SELECT SPECIES FROM AnimalStatus' ).fetchall()
   connection.close()

   assert result == 0
   assert rows == [ ( STORK, ) ]
   assert output == ''


def Test_CheckSchedules_TestFebruary_ExpectNotCompared(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ 'Zebra' ], [], [] )
   _install_page( monkeypatch, _page( [ 'Zebra' ] ) )

   result, output = _check( database, date( 2026, 2, 1 ), capsys )

   assert result == 0
   assert output == ''


def Test_CheckSchedules_TestOffDisplayOnSteadyDate_ExpectNotCompared(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [ STORK ],
      [ OffSeasonAnimal( STORK, STEADY.isoformat(), None ) ],
      [ SeasonCurve( STEADY, 1.0, 1.0 ) ],
   )
   _install_page( monkeypatch, _page( [ MARABOU_STORK ] ) )

   result, output = _check( database, STEADY, capsys )

   assert result == 0
   assert output == ''
