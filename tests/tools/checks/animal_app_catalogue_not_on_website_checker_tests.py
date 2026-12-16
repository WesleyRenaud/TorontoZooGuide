from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple
from urllib.parse import quote

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.app_string_provider import AppStringProvider
from tools.checks.animal_app_catalogue_not_on_website_checker import AnimalAppCatalogueNotOnWebsiteChecker
from tools.checks.animal_catalogue import AnimalCatalogue
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
OTHER_EXHIBIT = 'Other Exhibit'

class CheckResult( NamedTuple ):
   code: int
   output: str


LION = TestPlaces.animals.AFRICAN_LION
TODAY = date( 2026, 11, 3 )
SCHEMA = """
CREATE TABLE Animal (
   SPECIES TEXT NOT NULL,
   PRIMARY KEY ( SPECIES )
);
CREATE TABLE Enclosure (
   SPECIES TEXT NOT NULL,
   EXHIBIT TEXT NOT NULL
);
"""


def _write_database( path: Path, species: list[ str ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Animal ( SPECIES ) VALUES ( ? )',
      [ ( name, ) for name in species ],
   )
   connection.executemany(
      'INSERT INTO Enclosure ( SPECIES, EXHIBIT ) VALUES ( ?, ? )',
      [ ( name, AFRICA_SAVANNA ) for name in species ],
   )
   connection.commit()
   connection.close()


def _page( names: list[ str ], exhibit: str = AFRICA_SAVANNA ) -> str:
   parts = [ f'<h1>{ exhibit }</h1><a href="/animals/africa">Africa</a>' ]

   for name in names:
      href = quote( name, safe='' )
      parts.append( f'<a href="/animals/{ href }" class="thm"></a>' )

   return ''.join( parts )


def _install_pages(
      monkeypatch: pytest.MonkeyPatch,
      extras: dict[ str, list[ str ] ] | None = None,
      shared: list[ str ] | None = None ) -> None:
   extra_names = {} if extras == None else extras
   shared_names = [ LION ] if shared == None else shared

   def fetch_text( url: str ) -> str:
      path = url.rstrip( '/' ).rsplit( '/', 1 )[ -1 ]
      page = _page( shared_names )
      exhibit = TestPlaces.exhibits.AUSTRALASIA_PAVILION if path == 'australasia' else AFRICA_SAVANNA
      return page + _page( extra_names.get( path, [] ), exhibit )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      today: date,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   result = AnimalAppCatalogueNotOnWebsiteChecker.check_lists( database, today )
   return CheckResult( result, capsys.readouterr().out )


def Test_CheckLists_TestAppOnly_ExpectAppMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ LION, 'Penguin' ] )
   _install_pages( monkeypatch )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert CheckReport.category_line( 'checks.appCatalogueNotOnWebsite', 1 ) in output
   assert '  Penguin' in output
   assert CheckReport.text( 'checks.websiteCatalogueNotInApp' ) not in output


def Test_CheckLists_TestZebraInCanada_ExpectAllowed(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ LION, GREVY_S_ZEBRA ] )
   connection = sqlite3.connect( database )
   connection.execute(
      'INSERT INTO Enclosure ( SPECIES, EXHIBIT ) VALUES ( ?, ? )',
      ( GREVY_S_ZEBRA, CANADIAN_DOMAIN ),
   )
   connection.commit()
   connection.close()
   _install_pages( monkeypatch, { 'africa': [ GREVY_S_ZEBRA ] } )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=GREVY_S_ZEBRA, second=CANADIAN_DOMAIN ) not in output
   assert CheckReport.category_line( 'checks.appCatalogueNotOnWebsite', 0 ) in output


@pytest.mark.parametrize(
   ( 'species', 'exhibit' ),
   sorted( AnimalAppCatalogueNotOnWebsiteChecker.ALLOWED_APP_ONLY_ANIMALS ),
)
def Test_CheckLists_TestAllowedPairAndOtherExhibit_ExpectOnlyOtherExhibitFlagged(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch,
      species: str,
      exhibit: str ) -> None:
   monkeypatch.setattr(
      AnimalCatalogue,
      'load_species',
      lambda database: [
         AnimalSpeciesExhibit( species=species, exhibit=exhibit ),
         AnimalSpeciesExhibit( species=species, exhibit=OTHER_EXHIBIT ),
      ],
   )
   monkeypatch.setattr( AnimalCatalogue, 'fetch_website_animals', lambda: [] )

   result, output = _check( tmp_path / 'animals.db', TODAY, capsys )

   assert result == 1
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=species, second=OTHER_EXHIBIT ) in output
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=species, second=exhibit ) not in output
