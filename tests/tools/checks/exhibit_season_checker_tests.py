from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.date_values import DateValues
from tools.checks.check_email_renderer import CheckEmailRenderer
from tools.checks.check_report import CheckReport
from tools.checks.check_report_parser import CheckReportParser
from tools.checks.exhibit_detail_image import ExhibitDetailImage
from tools.checks.exhibit_season_checker import ExhibitSeasonChecker
from tools.checks.website_page import WebsitePage

DATE_2026_11_01 = DateValues.date_key_string( date( 2026, 11, 1 ) )
DATE_2026_11_11 = DateValues.date_key_string( date( 2026, 11, 11 ) )
DATE_2026_11_20 = DateValues.date_key_string( date( 2026, 11, 20 ) )
DATE_2026_11_22 = DateValues.date_key_string( date( 2026, 11, 22 ) )
DATE_2026_11_30 = DateValues.date_key_string( date( 2026, 11, 30 ) )
DATE_2027_03_31 = DateValues.date_key_string( date( 2027, 3, 31 ) )
TURKEY_VULTURE = 'Turkey Vulture'
TURKEY_VULTURE_2 = 'Turkey vulture'

class ExhibitMonths( NamedTuple ):
   start_month: int
   end_month: int


class ExhibitSeasonStatus( NamedTuple ):
   is_closed: int
   closed_start: str
   closed_end: str
   closed_for_season: int


class AnimalSeasonEnd( NamedTuple ):
   species: str
   start: str
   end: str
   off_for_season: int


class CheckResult( NamedTuple ):
   code: int
   output: str


TODAY = date( 2026, 11, 11 )
MAYAN = TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS
CANADIAN = TestPlaces.exhibits.CANADIAN_DOMAIN
SCHEMA = """
CREATE TABLE Exhibit (
   NAME TEXT NOT NULL PRIMARY KEY,
   OPEN_START_MONTH INTEGER,
   OPEN_END_MONTH INTEGER
);

CREATE TABLE ExhibitStatus (
   EXHIBIT TEXT NOT NULL PRIMARY KEY,
   IS_CLOSED INTEGER NOT NULL,
   CLOSED_MESSAGE TEXT,
   CLOSED_START TEXT,
   CLOSED_END TEXT,
   CLOSED_FOR_SEASON INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE Animal (
   SPECIES TEXT NOT NULL PRIMARY KEY
);

CREATE TABLE Enclosure (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL
);

CREATE TABLE EnclosureViewing (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL,
   NAME TEXT
);

CREATE TABLE AnimalStatus (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL,
   IS_OFF_DISPLAY INTEGER NOT NULL,
   VIEWING_SCOPE TEXT NOT NULL,
   OFF_DISPLAY_MESSAGE TEXT,
   OFF_DISPLAY_START TEXT,
   OFF_DISPLAY_END TEXT,
   OFF_DISPLAY_FOR_SEASON INTEGER NOT NULL,
   CLOSURE_UPDATE_TITLE TEXT,
   CLOSURE_UPDATE_START TEXT
);
"""


def _write_database(
      path: Path,
      exhibit: str,
      months: ExhibitMonths | None,
      species: list[ str ],
      status: ExhibitSeasonStatus | None = None ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   start_month = None if months is None else months[ 0 ]
   end_month = None if months is None else months[ 1 ]
   connection.execute(
      """   INSERT INTO Exhibit ( NAME, OPEN_START_MONTH, OPEN_END_MONTH )
            VALUES ( ?, ?, ? )
      """,
      ( exhibit, start_month, end_month ),
   )
   connection.executemany(
      'INSERT INTO Animal ( SPECIES ) VALUES ( ? )',
      [ ( name, ) for name in species ],
   )
   connection.executemany(
      'INSERT INTO Enclosure ( SPECIES, EXHIBIT ) VALUES ( ?, ? )',
      [ ( name, exhibit ) for name in species ],
   )
   connection.executemany(
      'INSERT INTO EnclosureViewing ( SPECIES, EXHIBIT, NAME ) VALUES ( ?, ?, NULL )',
      [ ( name, exhibit ) for name in species ],
   )

   if status is not None:
      closed, start, end, for_season = status
      connection.execute(
         """   INSERT INTO ExhibitStatus (
                  EXHIBIT,
                  IS_CLOSED,
                  CLOSED_START,
                  CLOSED_END,
                  CLOSED_FOR_SEASON
               ) VALUES ( ?, ?, ?, ?, ? )
         """,
         ( exhibit, closed, start, end, for_season ),
      )

   connection.commit()
   connection.close()


def _page( animals: list[ str ] ) -> str:
   cards = [
      (
         f'<a href="/animals/{ name.replace( " ", "%20" ) }">'
         '<span class="line2 status sseason">Off for the Season</span>'
         '</a>'
      )
      for name in animals
   ]
   return (
      '<div class="atitle" id="Americas">'
      + ''.join( cards )
      + '</div>'
   )


def _install_page( monkeypatch: pytest.MonkeyPatch, animals: list[ str ] ) -> None:
   def fetch_text( url: str ) -> str:
      return _page( animals )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   CheckReport.reset_fixed_count()
   result = ExhibitSeasonChecker.check_schedules( database, TODAY )
   return CheckResult( result, capsys.readouterr().out )


def _status( database: Path ) -> ExhibitSeasonStatus:
   connection = sqlite3.connect( database )
   row = connection.execute(
      """   SELECT IS_CLOSED, CLOSED_START, CLOSED_END, CLOSED_FOR_SEASON
            FROM ExhibitStatus
      """
   ).fetchone()
   connection.close()
   return ExhibitSeasonStatus( row[ 0 ], row[ 1 ], row[ 2 ], row[ 3 ] )


def _animal_ends( database: Path ) -> list[ AnimalSeasonEnd ]:
   connection = sqlite3.connect( database )
   rows = connection.execute(
      """   SELECT SPECIES, OFF_DISPLAY_START, OFF_DISPLAY_END, OFF_DISPLAY_FOR_SEASON
            FROM AnimalStatus
            ORDER BY SPECIES
      """
   ).fetchall()
   connection.close()
   return [ AnimalSeasonEnd( row[ 0 ], row[ 1 ], row[ 2 ], row[ 3 ] ) for row in rows ]


def Test_CheckSchedules_TestEveryAnimalOff_ExpectExhibitClosed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   species = [ 'Capybara', TURKEY_VULTURE ]
   _write_database( database, MAYAN, ExhibitMonths( 4, 10 ), species )
   _install_page( monkeypatch, [ TURKEY_VULTURE_2, 'Capybara' ] )

   result, output = _check( database, capsys )

   photo = ExhibitDetailImage.source( MAYAN )
   html = CheckEmailRenderer.render_html(
      (
         f'{ output }\n'
         f'{ CheckReportParser.format_counts( exhibits=result ) }\n\n'
         f'{ CheckReportParser.format_error_count( result ) }\n'
      ),
      0,
   )

   assert result == 0
   assert MAYAN in output
   assert photo in output
   assert CheckEmailRenderer.image_src( photo ) in html
   assert 'border:3px solid' not in html
   assert CheckReport.text( 'checks.setClosedForSeasonFrom' ) in output
   assert DateValues.display_date_string( date( 2027, 3, 31 ) ) in output
   assert _status( database ) == ExhibitSeasonStatus( 1, DATE_2026_11_11, DATE_2027_03_31, 1 )
   assert _animal_ends( database ) == [
      AnimalSeasonEnd( 'Capybara', DATE_2026_11_11, DATE_2027_03_31, 1 ),
      AnimalSeasonEnd( TURKEY_VULTURE, DATE_2026_11_11, DATE_2027_03_31, 1 ),
   ]


def Test_CheckSchedules_TestAppClosedWebOpen_ExpectReopened(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      CANADIAN,
      ExhibitMonths( 4, 11 ),
      [ 'Moose', 'Bison' ],
      ExhibitSeasonStatus( 1, DATE_2026_11_01, DATE_2027_03_31, 1 ),
   )
   _install_page( monkeypatch, [ 'Moose' ] )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.setOpenForSeasonFrom' ) in output
   assert DateValues.display_date_string( date( 2026, 11, 30 ) ) in output
   assert _status( database ) == ExhibitSeasonStatus( 0, DATE_2026_11_11, DATE_2026_11_30, 0 )
   assert _animal_ends( database ) == []


def Test_CheckSchedules_TestClosedBeyondTheWindow_ExpectShortened(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      MAYAN,
      ExhibitMonths( 4, 10 ),
      [ TURKEY_VULTURE ],
      ExhibitSeasonStatus( 1, DateValues.date_key_string( date( 2026, 10, 1 ) ), DateValues.date_key_string( date( 2027, 6, 30 ) ), 1 ),
   )
   _install_page( monkeypatch, [ TURKEY_VULTURE_2 ] )

   result, output = _check( database, capsys )

   assert result == 0
   assert _status( database ) == ExhibitSeasonStatus( 1, TODAY.isoformat(), DATE_2027_03_31, 1 )
   assert _animal_ends( database ) == [
      AnimalSeasonEnd( TURKEY_VULTURE, TODAY.isoformat(), DATE_2027_03_31, 1 ),
   ]


def Test_CheckSchedules_TestOpenBeyondTheWindow_ExpectShortened(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      CANADIAN,
      ExhibitMonths( 4, 11 ),
      [ 'Moose', 'Bison' ],
      ExhibitSeasonStatus( 0, DateValues.date_key_string( date( 2026, 4, 1 ) ), DateValues.date_key_string( date( 2026, 12, 31 ) ), 0 ),
   )
   _install_page( monkeypatch, [ 'Moose' ] )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.trimmedOpenForSeasonThrough' ) in output
   assert _status( database ) == ExhibitSeasonStatus( 0, TODAY.isoformat(), DATE_2026_11_30, 0 )


def Test_CheckSchedules_TestExpiredOpenWebStillOpen_ExpectReopened(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      MAYAN,
      ExhibitMonths( 4, 10 ),
      [ 'Capybara', TURKEY_VULTURE ],
      ExhibitSeasonStatus( 0, DateValues.date_key_string( date( 2026, 4, 29 ) ), DateValues.date_key_string( date( 2026, 10, 31 ) ), 0 ),
   )
   _install_page( monkeypatch, [ 'Capybara' ] )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.text( 'checks.setOpenForSeasonFrom' ) in output
   assert DateValues.display_date_string( date( 2026, 11, 25 ) ) in output
   assert _status( database ) == ExhibitSeasonStatus( 0, DATE_2026_11_11, DateValues.date_key_string( date( 2026, 11, 25 ) ), 0 )
   assert _animal_ends( database ) == []


def Test_CheckSchedules_TestFutureMaintenanceClosure_ExpectLeftAlone(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      CANADIAN,
      ExhibitMonths( 4, 11 ),
      [ 'Moose' ],
      ExhibitSeasonStatus( 1, DATE_2026_11_20, DATE_2026_11_22, 0 ),
   )
   _install_page( monkeypatch, [ 'Moose' ] )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 0 ) in output
   assert _status( database ) == ExhibitSeasonStatus( 1, DATE_2026_11_20, DATE_2026_11_22, 0 )


def Test_CheckSchedules_TestMaintenanceClosure_ExpectLeftAlone(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      CANADIAN,
      ExhibitMonths( 4, 11 ),
      [ 'Moose' ],
      ExhibitSeasonStatus( 1, DATE_2026_11_01, DATE_2026_11_20, 0 ),
   )
   _install_page( monkeypatch, [] )

   result, output = _check( database, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 0 ) in output
   assert _status( database ) == ExhibitSeasonStatus( 1, DATE_2026_11_01, DATE_2026_11_20, 0 )


def Test_CheckSchedules_TestYearRoundExhibitWithExpiredOpenStatus_ExpectLeftAlone(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   status = ExhibitSeasonStatus( 0, DATE_2026_11_01, DateValues.date_key_string( date( 2026, 11, 10 ) ), 0 )
   _write_database(
      database,
      TestPlaces.exhibits.AMERICAS_PAVILION,
      None,
      [ "Cuvier's Smooth-Fronted Caiman" ],
      status,
   )
   _install_page( monkeypatch, [] )

   result, output = _check( database, capsys )

   assert result == 0
   assert TestPlaces.exhibits.AMERICAS_PAVILION not in output
   assert CheckReport.category_line( 'checks.windowsDoNotAlign', 0 ) in output
   assert _status( database ) == status
   assert _animal_ends( database ) == []
