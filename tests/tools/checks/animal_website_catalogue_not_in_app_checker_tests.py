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
from tools.checks.animal_catalogue import AnimalCatalogue
from tools.checks.animal_detail_image import AnimalDetailImage
from tools.checks.animal_website_catalogue_not_in_app_checker import AnimalWebsiteCatalogueNotInAppChecker
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AUSTRALASIA_PAVILION = TestPlaces.exhibits.AUSTRALASIA_PAVILION
CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN
EDWARDS_S_PHEASANT = "Edwards's Pheasant"
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
LAU = 'Lau Banded Iguana'
LAU_BANDED_IGUANA = 'Lau banded iguana'
MANTELLA_POISON_FROG = 'Mantella (Poison Frog)'
RED_PANDA = TestPlaces.animals.RED_PANDA
WHITE_RHINOCEROS = 'White Rhinoceros'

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
      exhibit = AUSTRALASIA_PAVILION if path == 'australasia' else AFRICA_SAVANNA
      return page + _page( extra_names.get( path, [] ), exhibit )

   monkeypatch.setattr( WebsitePage, 'fetch_text', fetch_text )


def _check(
      database: Path,
      today: date,
      capsys: pytest.CaptureFixture[ str ] ) -> CheckResult:
   result = AnimalWebsiteCatalogueNotInAppChecker.check_lists( database, today )
   return CheckResult( result, capsys.readouterr().out )


def Test_CheckLists_TestWebsiteOnly_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ LION ] )
   _install_pages( monkeypatch, { 'africa': [ 'Tiger' ] } )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 1 ) in output
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first='Tiger', second=AFRICA_SAVANNA ) in output
   assert CheckReport.text( 'checks.appCatalogueNotOnWebsite' ) not in output


def Test_CheckLists_TestNormalizedNames_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         LION,
         'Naked Mole Rat',
         "Hamilton's Pond Turtle",
         'Green-Winged Dove',
         MANTELLA_POISON_FROG,
      ],
   )
   _install_pages(
      monkeypatch,
      {
         'africa': [
            'naked mole-rat',
            'Hamilton’s Pond Turtle',
            'Green-winged dove (grey-capped emerald dove)',
            MANTELLA_POISON_FROG,
         ],
      },
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 0 ) in output


def Test_CheckLists_TestKnownWebsiteAliases_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         LION,
         EDWARDS_S_PHEASANT,
         'Live Reef Corals',
         WHITE_RHINOCEROS,
         'Tri-Colour Shark',
         'Wood Bison',
      ],
   )
   _install_pages(
      monkeypatch,
      {
         'africa': [
            'Edwards’s pheasant',
            'Live reef corals',
            'White rhinoceros',
            'Tri-colour shark',
            'Wood bison - female herd',
            'Wood bison - male herd',
         ],
      },
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert EDWARDS_S_PHEASANT not in output
   assert WHITE_RHINOCEROS not in output
   assert 'Wood bison' not in output


def Test_CheckLists_TestDifferentSpellingsOnTwoExhibits_ExpectTwoListings(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ LION ] )
   _install_pages(
      monkeypatch,
      {
         'africa': [ LAU ],
         'australasia': [ LAU_BANDED_IGUANA ],
      },
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 2
   assert CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 2 ) in output
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=LAU, second=AFRICA_SAVANNA ) in output
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=LAU_BANDED_IGUANA, second=AUSTRALASIA_PAVILION ) in output


def Test_CheckLists_TestAllowedPairMissingFromApp_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( AnimalCatalogue, 'load_species', lambda database: [] )
   monkeypatch.setattr(
      AnimalCatalogue,
      'fetch_website_animals',
      lambda: [
         AnimalSpeciesExhibit( species=GREVY_S_ZEBRA, exhibit=CANADIAN_DOMAIN ),
      ],
   )

   result, output = _check( tmp_path / 'animals.db', TODAY, capsys )

   assert result == 1
   assert CheckReport.category_line( 'checks.websiteCatalogueNotInApp', 1 ) in output
   assert '  ' + AppStringProvider.format( 'format.middleDotPair', first=GREVY_S_ZEBRA, second=CANADIAN_DOMAIN ) in output


def Test_CheckLists_TestWebsiteMissAtKnownExhibit_ExpectAppPhoto(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( AnimalCatalogue, 'load_species', lambda database: [] )
   monkeypatch.setattr(
      AnimalCatalogue,
      'fetch_website_animals',
      lambda: [
         AnimalSpeciesExhibit( species=RED_PANDA, exhibit=AFRICA_SAVANNA ),
      ],
   )

   result, output = _check( tmp_path / 'animals.db', TODAY, capsys )
   photo = AnimalDetailImage.source( AFRICA_SAVANNA, RED_PANDA )

   assert result == 1
   assert photo in output
   assert TestPlaces.exhibits.EURASIA_WILDS not in output
