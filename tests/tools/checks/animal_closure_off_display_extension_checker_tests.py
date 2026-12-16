from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.app_string_provider import AppStringProvider
from api.shared.date_values import DateValues
from tools.checks.animal_closure_off_display_extension_checker import AnimalClosureOffDisplayExtensionChecker as CHECKER
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

GIBBON_HABITAT = 'Gibbon habitat'
INDOOR_HABITAT = 'Indoor habitat'
OUTDOOR_HABITAT = 'Outdoor habitat'
PANDA_HABITAT = 'Panda habitat'
SEASONAL_HABITAT = 'Seasonal habitat'
TAPIR_HABITAT = 'Tapir habitat'

class AnimalScope( NamedTuple ):
   species: str
   scope: str


TODAY = date( 2026, 11, 8 )
LAST_DAY = DateValues.date_key_string( date( 2026, 11, 8 ) )
LATER = DateValues.date_key_string( date( 2026, 11, 12 ) )
EXTENDED = date( 2026, 12, 8 )
EXHIBIT = TestPlaces.exhibits.INDO_MALAYA_PAVILION
ORANGUTAN = TestPlaces.animals.SUMATRAN_ORANGUTAN
GIBBON = 'White-Handed Gibbon'
TAPIR = 'Malayan Tapir'
PANDA = TestPlaces.animals.RED_PANDA
SEASONAL = 'Binturong'
ORANGUTAN_UPDATE = 'Indoor Orangutan Habitat Closure'
ORANGUTAN_START = DateValues.date_key_string( date( 2026, 5, 13 ) )
EURASIA_UPDATE = 'Eurasia Loop Partial Closure'
EURASIA_START = DateValues.date_key_string( date( 2026, 5, 3 ) )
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

CREATE TABLE ZooUpdate (
   TITLE          TEXT NOT NULL,
   DESCRIPTION    TEXT,
   UPDATE_TYPE    TEXT,
   START_DATE     DATE NOT NULL,
   END_DATE       DATE,
   PRIMARY KEY ( TITLE, START_DATE )
);
"""


def _database( path: Path ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.execute(
      """   INSERT INTO ZooUpdate ( TITLE, DESCRIPTION, UPDATE_TYPE, START_DATE, END_DATE )
            VALUES ( ?, '', 'Closure', ?, ? )
      """,
      ( ORANGUTAN_UPDATE, ORANGUTAN_START, LAST_DAY ),
   )
   connection.execute(
      """   INSERT INTO ZooUpdate ( TITLE, DESCRIPTION, UPDATE_TYPE, START_DATE, END_DATE )
            VALUES ( ?, '', 'Closure', ?, NULL )
      """,
      ( EURASIA_UPDATE, EURASIA_START ),
   )
   rows = (
      ( ORANGUTAN, EXHIBIT, 1, INDOOR_HABITAT, LAST_DAY, 0, ORANGUTAN_UPDATE, ORANGUTAN_START ),
      ( ORANGUTAN, EXHIBIT, 1, OUTDOOR_HABITAT, LAST_DAY, 0, ORANGUTAN_UPDATE, ORANGUTAN_START ),
      ( GIBBON, EXHIBIT, 1, GIBBON_HABITAT, LATER, 0, ORANGUTAN_UPDATE, ORANGUTAN_START ),
      ( TAPIR, EXHIBIT, 0, TAPIR_HABITAT, LAST_DAY, 0, ORANGUTAN_UPDATE, ORANGUTAN_START ),
      ( SEASONAL, EXHIBIT, 1, SEASONAL_HABITAT, LAST_DAY, 1, ORANGUTAN_UPDATE, ORANGUTAN_START ),
      ( PANDA, TestPlaces.exhibits.EURASIA_WILDS, 1, PANDA_HABITAT, LAST_DAY, 0, EURASIA_UPDATE, EURASIA_START ),
   )

   for species, exhibit, off_display, scope, end, for_season, title, start in rows:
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
               ) VALUES ( ?, ?, ?, ?, '', ?, ?, ?, ?, ? )
         """,
         ( species, exhibit, off_display, scope, ORANGUTAN_START, end, for_season, title, start ),
      )

   connection.commit()
   connection.close()


def _page( names: list[ str ] ) -> str:
   cards = []

   for name in names:
      href = name.replace( ' ', '%20' )
      cards.append(
         f'<a href="/animals/{ href }">'
         '<span class="line2 status notviewable">Temporarily Not Viewable</span>'
         '</a>'
      )

   cards.append(
      '<a href="/animals/Marabou%20Stork">'
      '<span class="line2 status sseason">Off for the Season</span>'
      '</a>'
   )
   return (
      '<div class="atitle scrolling-title" id="Indo-Malaya">'
      + ''.join( cards )
      + '</div>'
   )


def _install_page( monkeypatch: pytest.MonkeyPatch, names: list[ str ] ) -> None:
   def fetch_text( url: str ) -> str:
      return _page( names )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _line( species: str, exhibit: str, scope: str ) -> str:
   name = species

   if scope != '':
      name = name + AppStringProvider.format( 'format.bulletSeparator' ) + scope

   lines = [
      CheckReport.text( 'checks.categoryItem' )
      + AppStringProvider.format( 'format.middleDotPair', first=name, second=exhibit )
   ]
   lines.append( CheckReport.detail_item(
      CheckReport.text( 'checks.photo' )
      + AnimalDetailImage.source( exhibit, species )
   ) )
   lines.append( CheckReport.detail_item(
      CheckReport.text( 'checks.extendedOffDisplayThrough' )
      + DateValues.format_display_date_value( EXTENDED )
      + CheckReport.text( 'checks.period' )
   ) )
   return '\n'.join( lines )


def _ends( path: Path ) -> dict[ AnimalScope, str | None ]:
   connection = sqlite3.connect( path )
   rows = connection.execute(
      """   SELECT SPECIES, VIEWING_SCOPE, OFF_DISPLAY_END
            FROM AnimalStatus
      """
   ).fetchall()
   connection.close()
   return {
      AnimalScope( species, scope ): end
      for species, scope, end in rows
   }


def _update_end( path: Path, title: str ) -> str | None:
   connection = sqlite3.connect( path )
   row = connection.execute(
      'SELECT END_DATE FROM ZooUpdate WHERE TITLE = ?',
      ( title, ),
   ).fetchone()
   connection.close()
   return row[ 0 ]


def Test_CheckSchedules_TestLinkedAnimalReturnsTomorrow_ExpectClosureExtended(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _database( database )
   _install_page( monkeypatch, [ ORANGUTAN, GIBBON, TAPIR ] )
   CheckReport.reset_fixed_count()

   result = CHECKER.check_schedules( database, TODAY )
   output = capsys.readouterr().out

   assert result == 0
   assert CheckReport.fixed_count == 3
   assert _update_end( database, ORANGUTAN_UPDATE ) == EXTENDED.isoformat()
   assert _update_end( database, EURASIA_UPDATE ) == None
   ends = _ends( database )
   assert ends[ AnimalScope( ORANGUTAN, INDOOR_HABITAT ) ] == EXTENDED.isoformat()
   assert ends[ ( ORANGUTAN, OUTDOOR_HABITAT ) ] == EXTENDED.isoformat()
   assert ends[ AnimalScope( GIBBON, GIBBON_HABITAT ) ] == EXTENDED.isoformat()
   assert ends[ ( TAPIR, TAPIR_HABITAT ) ] == LAST_DAY
   assert ends[ ( SEASONAL, SEASONAL_HABITAT ) ] == LAST_DAY
   assert ends[ AnimalScope( PANDA, PANDA_HABITAT ) ] == LAST_DAY
   assert output == (
      CheckReport.heading( 'closureOffDisplay', TODAY )
      + '\n\n'
      + CheckReport.category_line( 'checks.closureOffDisplayEndingWithinTheMonth', 3 )
      + '\n'
      + _line( ORANGUTAN, EXHIBIT, INDOOR_HABITAT )
      + '\n'
      + _line( ORANGUTAN, EXHIBIT, OUTDOOR_HABITAT )
      + '\n'
      + _line( GIBBON, EXHIBIT, GIBBON_HABITAT )
      + '\n\n'
   )


def Test_CheckSchedules_TestReturningTomorrowNotOnWebsite_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _database( database )
   _install_page( monkeypatch, [ TAPIR ] )
   CheckReport.reset_fixed_count()

   result = CHECKER.check_schedules( database, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert capsys.readouterr().out == ''
   assert _update_end( database, ORANGUTAN_UPDATE ) == LAST_DAY
   assert _ends( database )[ AnimalScope( ORANGUTAN, INDOOR_HABITAT ) ] == LAST_DAY
   assert _ends( database )[ AnimalScope( GIBBON, GIBBON_HABITAT ) ] == LATER


def Test_CheckSchedules_TestEndInsideTheMonth_ExpectExtended(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _database( database )
   connection = sqlite3.connect( database )
   connection.execute(
      """   UPDATE AnimalStatus
            SET OFF_DISPLAY_END = ?
            WHERE OFF_DISPLAY_END = ?
               AND OFF_DISPLAY_FOR_SEASON = 0
      """,
      ( LATER, LAST_DAY ),
   )
   connection.execute(
      'UPDATE ZooUpdate SET END_DATE = ? WHERE TITLE = ?',
      ( LATER, ORANGUTAN_UPDATE ),
   )
   connection.commit()
   connection.close()
   _install_page( monkeypatch, [ ORANGUTAN, GIBBON, PANDA ] )
   CheckReport.reset_fixed_count()

   result = CHECKER.check_schedules( database, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 4
   assert _ends( database )[ AnimalScope( ORANGUTAN, INDOOR_HABITAT ) ] == EXTENDED.isoformat()
   assert _ends( database )[ AnimalScope( GIBBON, GIBBON_HABITAT ) ] == EXTENDED.isoformat()
   assert _ends( database )[ AnimalScope( PANDA, PANDA_HABITAT ) ] == EXTENDED.isoformat()
   assert _update_end( database, ORANGUTAN_UPDATE ) == EXTENDED.isoformat()
   assert _update_end( database, EURASIA_UPDATE ) == None
   assert CheckReport.category_line( 'checks.closureOffDisplayEndingWithinTheMonth', 4 ) in capsys.readouterr().out


def Test_CheckSchedules_TestEndAlreadyAMonthOut_ExpectUnchanged(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database = tmp_path / 'animals.db'
   _database( database )
   kept = EXTENDED.isoformat()
   connection = sqlite3.connect( database )
   connection.execute(
      """   UPDATE AnimalStatus
            SET OFF_DISPLAY_END = ?
            WHERE OFF_DISPLAY_FOR_SEASON = 0
      """,
      ( kept, ),
   )
   connection.execute(
      'UPDATE ZooUpdate SET END_DATE = ? WHERE TITLE = ?',
      ( kept, ORANGUTAN_UPDATE ),
   )
   connection.commit()
   connection.close()
   _install_page( monkeypatch, [ ORANGUTAN, GIBBON, PANDA ] )
   CheckReport.reset_fixed_count()

   result = CHECKER.check_schedules( database, TODAY )

   assert result == 0
   assert CheckReport.fixed_count == 0
   assert capsys.readouterr().out == ''
   assert _ends( database )[ AnimalScope( ORANGUTAN, INDOOR_HABITAT ) ] == kept
   assert _ends( database )[ AnimalScope( GIBBON, GIBBON_HABITAT ) ] == kept
   assert _update_end( database, ORANGUTAN_UPDATE ) == kept
   assert _update_end( database, EURASIA_UPDATE ) == None
