from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from api.updates.domain.update_type import UpdateType
from tools.checks.check_report import CheckReport
from tools.checks.closure_update_checker import ClosureUpdateChecker
from tools.checks.website_page import WebsitePage

DATE_2026_05_01 = DateValues.date_key_string( date( 2026, 5, 1 ) )
DATE_2026_05_02 = DateValues.date_key_string( date( 2026, 5, 2 ) )
DATE_2026_05_03 = DateValues.date_key_string( date( 2026, 5, 3 ) )
DATE_2026_05_13 = DateValues.date_key_string( date( 2026, 5, 13 ) )
DATE_2026_06_01 = DateValues.date_key_string( date( 2026, 6, 1 ) )
DATE_2026_11_10 = DateValues.date_key_string( date( 2026, 11, 10 ) )
DATE_2026_11_11 = DateValues.date_key_string( date( 2026, 11, 11 ) )
DATE_2026_11_20 = DateValues.date_key_string( date( 2026, 11, 20 ) )
DATE_2026_12_11 = DateValues.date_key_string( date( 2026, 12, 11 ) )
DATE_2027_06_01 = DateValues.date_key_string( date( 2027, 6, 1 ) )
FENNEC_FOX = 'Fennec fox'
GIFT_SHOP_PATH = 'Gift shop path'
INDOOR_ORANGUTAN_HABITAT_CLOSURE = 'Indoor Orangutan Habitat Closure'
INDO_MALAYA_PAVILION_CONSTRUCTION = 'Indo-Malaya Pavilion Construction'
NEW_BABY_CAMEL = 'New Baby Camel!'
PATHWAY_IS_CLOSED = 'Pathway is closed.'
PAVILION_IS_CLOSED = 'Pavilion is closed.'
SUMATRAN_ORANGUTAN = 'Sumatran orangutan'
TRAIL_IS_CLOSED = 'Trail is closed.'

class AnimalClosureUpdate( NamedTuple ):
   species: str
   title: str
   start: str


TODAY = date( 2026, 11, 11 )
SCHEMA = """
CREATE TABLE ZooUpdate (
   TITLE TEXT NOT NULL,
   DESCRIPTION TEXT NOT NULL,
   UPDATE_TYPE TEXT NOT NULL,
   START_DATE TEXT NOT NULL,
   END_DATE TEXT,
   PRIMARY KEY (TITLE, START_DATE)
);

CREATE TABLE AnimalStatus (
   SPECIES TEXT,
   EXHIBIT TEXT,
   IS_OFF_DISPLAY INTEGER,
   OFF_DISPLAY_FOR_SEASON INTEGER,
   OFF_DISPLAY_END TEXT,
   CLOSURE_UPDATE_TITLE TEXT,
   CLOSURE_UPDATE_START TEXT,
   VIEWING_SCOPE TEXT
);
"""


def page( boxes: list[ str ] ) -> str:
   body = ''.join( f'<div class="box">{ box }</div>' for box in boxes )
   return f'<h2 id="notices">Notices</h2>{ body }<h2 id="animals">Animals</h2>'


def database( path: Path ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.commit()
   connection.close()


def insert_update(
      path: Path,
      title: str,
      description: str,
      update_type: str,
      start: str,
      end: str | None ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      """   INSERT INTO ZooUpdate (
               TITLE, DESCRIPTION, UPDATE_TYPE, START_DATE, END_DATE
            ) VALUES (?, ?, ?, ?, ?)
      """,
      ( title, description, update_type, start, end ),
   )
   connection.commit()
   connection.close()


def insert_animal(
      path: Path,
      species: str,
      title: str,
      start: str ) -> None:
   connection = sqlite3.connect( path )
   connection.execute(
      """   INSERT INTO AnimalStatus (
               SPECIES, EXHIBIT, IS_OFF_DISPLAY, OFF_DISPLAY_FOR_SEASON,
               OFF_DISPLAY_END, CLOSURE_UPDATE_TITLE, CLOSURE_UPDATE_START
            ) VALUES (?, ?, 1, 0, ?, ?, ?)
      """,
      ( species, TestPlaces.exhibits.INDO_MALAYA_PAVILION, DATE_2026_11_20, title, start ),
   )
   connection.commit()
   connection.close()


def rows( path: Path ) -> list[ sqlite3.Row ]:
   connection = sqlite3.connect( path )
   connection.row_factory = sqlite3.Row
   loaded = connection.execute(
      """   SELECT TITLE, DESCRIPTION, UPDATE_TYPE, START_DATE, END_DATE
            FROM ZooUpdate
            ORDER BY TITLE, START_DATE
      """
   ).fetchall()
   connection.close()
   return loaded


def animals( path: Path ) -> list[ AnimalClosureUpdate ]:
   connection = sqlite3.connect( path )
   loaded = connection.execute(
      """   SELECT SPECIES, CLOSURE_UPDATE_TITLE, CLOSURE_UPDATE_START
            FROM AnimalStatus
            ORDER BY SPECIES
      """
   ).fetchall()
   connection.close()
   return [ AnimalClosureUpdate( *row ) for row in loaded ]


def Test_CheckSchedules_TestNewClosure_ExpectMonthLongUpdate(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_update(
      database_path,
      NEW_BABY_CAMEL,
      'A calf was born.',
      UpdateType.ANIMAL_BIRTH.value,
      DATE_2026_05_03,
      None,
   )
   monkeypatch.setattr(
      WebsitePage,
      'fetch_text',
      lambda url: page( [
         '<p><strong>Please note that some outdoor animals may not be viewable.</strong></p>',
         '<p><strong>The polar bear underwater viewing area is closed for maintenance.</strong></p>',
      ] ),
   )
   CheckReport.reset_fixed_count()

   result = ClosureUpdateChecker.check_schedules( database_path, TODAY )

   assert result == 0
   assert 'polar bear underwater viewing area is closed' in capsys.readouterr().out
   stored = {
      row[ 'TITLE' ]: ( row[ 'UPDATE_TYPE' ], row[ 'START_DATE' ], row[ 'END_DATE' ] )
      for row in rows( database_path )
   }
   assert stored[ NEW_BABY_CAMEL ] == ( 'Animal Birth', DATE_2026_05_03, None )
   assert stored[
      'The polar bear underwater viewing area is closed for maintenance.'
   ] == ( 'Closure', DATE_2026_11_11, DATE_2026_12_11 )


def Test_CheckSchedules_TestMatchingEnds_ExpectMonthWithoutCuttingLonger(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_update(
      database_path,
      PATHWAY_IS_CLOSED,
      '',
      UpdateType.CLOSURE.value,
      DATE_2026_05_03,
      DATE_2026_11_20,
   )
   insert_update(
      database_path,
      PAVILION_IS_CLOSED,
      '',
      UpdateType.CLOSURE.value,
      DATE_2026_05_01,
      DATE_2027_06_01,
   )
   insert_update(
      database_path,
      TRAIL_IS_CLOSED,
      '',
      UpdateType.CLOSURE.value,
      DATE_2026_05_02,
      None,
   )
   monkeypatch.setattr(
      WebsitePage,
      'fetch_text',
      lambda url: page( [
         '<p><strong>Pathway is closed.</strong></p>',
         '<p><strong>Pavilion is closed.</strong></p>',
         '<p><strong>Trail is closed.</strong></p>',
      ] ),
   )
   CheckReport.reset_fixed_count()

   ClosureUpdateChecker.check_schedules( database_path, TODAY )

   stored = {
      row[ 'TITLE' ]: ( row[ 'START_DATE' ], row[ 'END_DATE' ] )
      for row in rows( database_path )
   }
   assert stored[ PATHWAY_IS_CLOSED ] == ( DATE_2026_05_03, DATE_2026_12_11 )
   assert stored[ PAVILION_IS_CLOSED ] == ( DATE_2026_05_01, DATE_2027_06_01 )
   assert stored[ TRAIL_IS_CLOSED ] == ( DATE_2026_05_02, None )


def Test_CheckSchedules_TestDifferentWording_ExpectReplacementAndMovedAnimal(
      tmp_path: Path,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database_path = tmp_path / 'animals.db'
   database( database_path )
   insert_update(
      database_path,
      INDOOR_ORANGUTAN_HABITAT_CLOSURE,
      'Old wording.',
      UpdateType.CLOSURE.value,
      DATE_2026_05_13,
      DATE_2026_11_20,
   )
   insert_update(
      database_path,
      GIFT_SHOP_PATH,
      'The shop path is closed.',
      UpdateType.CLOSURE.value,
      DATE_2026_06_01,
      DateValues.date_key_string( date( 2026, 12, 1 ) ),
   )
   insert_animal(
      database_path,
      SUMATRAN_ORANGUTAN,
      INDOOR_ORANGUTAN_HABITAT_CLOSURE,
      DATE_2026_05_13,
   )
   insert_animal(
      database_path,
      FENNEC_FOX,
      GIFT_SHOP_PATH,
      DATE_2026_06_01,
   )
   monkeypatch.setattr(
      WebsitePage,
      'fetch_text',
      lambda url: page( [
         '<details><summary><strong>Indo-Malaya Pavilion Construction</strong></summary>'
         '<p>The Sumatran orangutan indoor habitat is closed due to construction.</p>'
         '</details>',
      ] ),
   )
   CheckReport.reset_fixed_count()

   ClosureUpdateChecker.check_schedules( database_path, TODAY )

   stored = {
      ( row[ 'TITLE' ], row[ 'START_DATE' ] ): row[ 'END_DATE' ]
      for row in rows( database_path )
   }
   assert stored[ ( INDOOR_ORANGUTAN_HABITAT_CLOSURE, DATE_2026_05_13 ) ] == DATE_2026_11_10
   assert stored[ ( GIFT_SHOP_PATH, DATE_2026_06_01 ) ] == DATE_2026_11_10
   assert stored[ ( INDO_MALAYA_PAVILION_CONSTRUCTION, DATE_2026_11_11 ) ] == DATE_2026_12_11
   assert animals( database_path ) == [
      AnimalClosureUpdate( FENNEC_FOX, GIFT_SHOP_PATH, DATE_2026_06_01 ),
      AnimalClosureUpdate( SUMATRAN_ORANGUTAN, INDO_MALAYA_PAVILION_CONSTRUCTION, DATE_2026_11_11 ),
   ]
