from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from tools.checks.animal_temporary_off_display_extension_checker import AnimalTemporaryOffDisplayExtensionChecker as CHECKER
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

DATE_2026_11_20 = DateValues.date_key_string( date( 2026, 11, 20 ) )
FEMALE_HERD = 'Female Herd'
LAPSED = DateValues.date_key_string( date( 2026, 12, 1 ) )

class OffDisplayWindow( NamedTuple ):
   start: str
   end: str | None


class StatusKey( NamedTuple ):
   species: str
   scope: str


TODAY = date( 2026, 12, 3 )
SOON = DateValues.date_key_string( date( 2026, 12, 8 ) )
TOMORROW = DateValues.date_key_string( date( 2026, 12, 4 ) )
HORIZON = DateValues.date_key_string( date( 2026, 12, 10 ) )
BEYOND = DateValues.date_key_string( date( 2026, 12, 17 ) )
STARTED = LAPSED
SNOW_LEOPARD = TestPlaces.animals.SNOW_LEOPARD
BETTONG = 'Brush-tailed Bettong'
CAIMAN = 'Dwarf Caiman'
SEAL = 'Harbour Seal'
BISON = 'Wood Bison'
STORK = TestPlaces.animals.MARABOU_STORK
ORANGUTAN = TestPlaces.animals.SUMATRAN_ORANGUTAN
TAPIR = 'Malayan Tapir'
HERON = 'Night Heron'
EURASIA = TestPlaces.exhibits.EURASIA_WILDS
AUSTRALASIA = TestPlaces.exhibits.AUSTRALASIA_PAVILION
AMERICAS = TestPlaces.exhibits.AMERICAS_PAVILION
CANADIAN = TestPlaces.exhibits.CANADIAN_DOMAIN
AFRICA = TestPlaces.exhibits.AFRICA_SAVANNA
INDO_MALAYA = TestPlaces.exhibits.INDO_MALAYA_PAVILION
CLOSURE = 'Indoor Orangutan Habitat Closure'
CLOSURE_START = DateValues.date_key_string( date( 2026, 5, 13 ) )
LISTED = {
   EURASIA: [ SNOW_LEOPARD ],
   AUSTRALASIA: [ BETTONG ],
   AMERICAS: [ CAIMAN ],
   CANADIAN: [ BISON, SEAL ],
   AFRICA: [ STORK ],
   INDO_MALAYA: [ ORANGUTAN, HERON ],
}
EXTENDED_ROWS = {
   StatusKey( SNOW_LEOPARD, '' ): ( STARTED, HORIZON ),
   StatusKey( BETTONG, TestPlaces.enclosures.OUTDOOR ): ( STARTED, HORIZON ),
   StatusKey( BETTONG, TestPlaces.enclosures.INDOOR ): ( STARTED, HORIZON ),
   StatusKey( HERON, '' ): ( DATE_2026_11_20, HORIZON ),
}
SCHEMA = """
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
   CLOSURE_UPDATE_START    DATE,
   PRIMARY KEY ( SPECIES, EXHIBIT, VIEWING_SCOPE )
);
"""
ROWS = (
   ( SNOW_LEOPARD, EURASIA, '', STARTED, SOON, 0, None, None ),
   ( BETTONG, AUSTRALASIA, TestPlaces.enclosures.OUTDOOR, STARTED, TOMORROW, 0, None, None ),
   ( BETTONG, AUSTRALASIA, TestPlaces.enclosures.INDOOR, STARTED, TODAY.isoformat(), 0, None, None ),
   ( CAIMAN, AMERICAS, '', STARTED, BEYOND, 0, None, None ),
   ( SEAL, CANADIAN, '', STARTED, HORIZON, 0, None, None ),
   ( BISON, CANADIAN, FEMALE_HERD, STARTED, None, 0, None, None ),
   ( STORK, AFRICA, '', STARTED, SOON, 1, None, None ),
   ( ORANGUTAN, INDO_MALAYA, TestPlaces.enclosures.INDOOR, STARTED, SOON, 0, CLOSURE, CLOSURE_START ),
   ( TAPIR, INDO_MALAYA, '', STARTED, SOON, 0, None, None ),
   ( HERON, INDO_MALAYA, '', DATE_2026_11_20, LAPSED, 0, None, None ),
)


@pytest.fixture
def database( tmp_path: Path ) -> Path:
   path = tmp_path / 'animals.db'
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )

   for species, exhibit, scope, start, end, for_season, title, title_start in ROWS:
      connection.execute(
         """   INSERT INTO AnimalStatus (
                  SPECIES,
                  EXHIBIT,
                  IS_OFF_DISPLAY,
                  VIEWING_SCOPE,
                  OFF_DISPLAY_MESSAGE,
                  OFF_DISPLAY_START,
                  OFF_DISPLAY_END,
                  OFF_DISPLAY_FOR_SEASON,
                  CLOSURE_UPDATE_TITLE,
                  CLOSURE_UPDATE_START
               ) VALUES ( ?, ?, 1, ?, '', ?, ?, ?, ?, ? )
         """,
         ( species, exhibit, scope, start, end, for_season, title, title_start ),
      )

   connection.commit()
   connection.close()
   return path


@pytest.fixture( autouse=True )
def fresh_report() -> None:
   CheckReport.reset_fixed_count()


def _page( listed: dict[ str, list[ str ] ] ) -> str:
   blocks = []

   for section, names in listed.items():
      cards = ''.join(
         f'<a href="/animals/{ name.replace( " ", "%20" ) }">'
         '<span class="line2 status notviewable">Temporarily Not Viewable</span>'
         '</a>'
         for name in names
      )
      blocks.append(
         f'<div class="atitle scrolling-title" id="{ section }">{ cards }</div>'
      )

   return ''.join( blocks )


def _install_page( monkeypatch: pytest.MonkeyPatch, listed: dict[ str, list[ str ] ] ) -> None:
   def fetch_text( url: str ) -> str:
      return _page( listed )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _rows( path: Path ) -> dict[ StatusKey, OffDisplayWindow ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      'SELECT SPECIES, VIEWING_SCOPE, OFF_DISPLAY_START, OFF_DISPLAY_END FROM AnimalStatus'
   ).fetchall()
   connection.close()
   return {
      StatusKey( species, scope ): OffDisplayWindow( start, end )
      for species, scope, start, end in rows
   }


def Test_CheckSchedules_TestCoveredAndStillListed_ExpectEndExtendedStartKept(
      database: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   _install_page( monkeypatch, LISTED )
   before = _rows( database )

   result = CHECKER.check_schedules( database, TODAY )

   after = _rows( database )
   assert result == 0
   assert CheckReport.fixed_count == 4
   output = capsys.readouterr().out
   assert output.startswith( CheckReport.heading( 'temporaryOffDisplay', TODAY ) )
   assert CheckReport.category_line( 'checks.temporaryOffDisplayOnWebsiteAndInApp', 4 ) in output
   assert after == { **before, **EXTENDED_ROWS }


def Test_CheckSchedules_TestEndAtOrBeyondAWeek_ExpectUnchanged(
      database: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _install_page( monkeypatch, LISTED )

   CHECKER.check_schedules( database, TODAY )

   after = _rows( database )
   assert after[ StatusKey( CAIMAN, '' ) ] == OffDisplayWindow( STARTED, BEYOND )
   assert after[ StatusKey( SEAL, '' ) ] == OffDisplayWindow( STARTED, HORIZON )


def Test_CheckSchedules_TestOpenEnded_ExpectUnchanged(
      database: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _install_page( monkeypatch, LISTED )

   CHECKER.check_schedules( database, TODAY )

   assert _rows( database )[ StatusKey( BISON, FEMALE_HERD ) ] == OffDisplayWindow( STARTED, None )


def Test_CheckSchedules_TestSeasonalAndClosureLinked_ExpectUnchanged(
      database: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _install_page( monkeypatch, LISTED )

   CHECKER.check_schedules( database, TODAY )

   after = _rows( database )
   assert after[ StatusKey( STORK, '' ) ] == OffDisplayWindow( STARTED, SOON )
   assert after[ StatusKey( ORANGUTAN, TestPlaces.enclosures.INDOOR ) ] == OffDisplayWindow( STARTED, SOON )


def Test_CheckSchedules_TestNotListedOnWebsite_ExpectUnchanged(
      database: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   _install_page( monkeypatch, { INDO_MALAYA: [ ORANGUTAN ] } )

   result = CHECKER.check_schedules( database, TODAY )

   after = _rows( database )
   assert result == 0
   assert CheckReport.fixed_count == 0
   assert capsys.readouterr().out == ''
   assert after[ StatusKey( SNOW_LEOPARD, '' ) ] == OffDisplayWindow( STARTED, SOON )
   assert after[ StatusKey( TAPIR, '' ) ] == OffDisplayWindow( STARTED, SOON )


def Test_CheckSchedules_TestLapsedAndStillListed_ExpectEndExtendedStartKept(
      database: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _install_page( monkeypatch, LISTED )

   CHECKER.check_schedules( database, TODAY )

   assert _rows( database )[ StatusKey( HERON, '' ) ] == OffDisplayWindow( DATE_2026_11_20, HORIZON )


def Test_CheckSchedules_TestEndsAtOrBeyondAWeekAndCovering_ExpectNoWebsiteRequest(
      database: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   connection = sqlite3.connect( database )
   connection.execute(
      'UPDATE AnimalStatus SET OFF_DISPLAY_END = ? WHERE OFF_DISPLAY_END IS NOT NULL',
      ( BEYOND, ),
   )
   connection.commit()
   connection.close()

   def fetch_text( url: str ) -> str:
      raise AssertionError( url )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )

   result = CHECKER.check_schedules( database, TODAY )

   assert result == 0
   assert capsys.readouterr().out == ''


def Test_Main_TestMissingDatabase_ExpectCouldNotFinish(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   monkeypatch.setattr(
      'sys.argv',
      [ 'checker', '--database', str( tmp_path / 'missing.db' ) ],
   )

   assert CHECKER.main() == CheckExitCode.COULD_NOT_FINISH
   assert capsys.readouterr().err != ''
