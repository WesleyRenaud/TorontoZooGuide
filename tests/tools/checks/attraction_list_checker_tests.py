from __future__ import annotations

from datetime import date
from pathlib import Path
import sqlite3
from typing import NamedTuple

from api_test_support.test_places import TestPlaces
import pytest

from tools.checks.attraction_list_checker import AttractionListChecker as attraction_list_checker
from tools.checks.attraction_listing import AttractionListing
from tools.checks.check_report import CheckReport
from tools.checks.website_page import WebsitePage

FACE_PAINTING_BODY_ART_AND_HENNA = 'Face Painting, Body Art, and Henna!'
STINGRAY_BAY = 'Stingray Bay'
STINGRAY_BAY_2 = '  Stingray Bay'

class AttractionLink( NamedTuple ):
   name: str
   link: str


class PageCard( NamedTuple ):
   href: str
   title: str


class CheckResult( NamedTuple ):
   code: int
   output: str


SPLASH = TestPlaces.attractions.SPLASH_ISLAND
CLIMB = 'Gorilla Climb Ropes Course'
FRONT_GATES = 'Face Painting, Caricatures and Henna! - Front Gates'
TUNDRA = 'Face Painting, Caricatures and Henna! - Tundra Trek'
FACE_PAINTING_LINK = 'https://www.torontozoo.com/tz/facepainting'
TODAY = date( 2026, 11, 3 )
SCHEMA = """
CREATE TABLE Attraction (
   NAME TEXT NOT NULL,
   INFO_LINK TEXT NOT NULL,
   PRIMARY KEY ( NAME )
);
"""


def _write_database( path: Path, attractions: list[ AttractionLink ] ) -> None:
   connection = sqlite3.connect( path )
   connection.executescript( SCHEMA )
   connection.executemany(
      'INSERT INTO Attraction ( NAME, INFO_LINK ) VALUES ( ?, ? )',
      attractions,
   )
   connection.commit()
   connection.close()


def _page( cards: list[ PageCard ] ) -> str:
   parts = [ '<a href="/tz/carousel">Conservation Carousel</a>' ]

   for href, title in cards:
      parts.append(
         f'<a class="col3" href="{ href }">'
         f'<div class="col3title">{ title }</div>'
         '<span class="opentxt">Open Daily</span>'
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
   result = attraction_list_checker.check_lists( database, today )
   return CheckResult( result, capsys.readouterr().out )


def Test_CheckLists_TestWebsiteOnly_ExpectWebsiteMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ] )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH ),
         PageCard( '/tz/stingray', STINGRAY_BAY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert CheckReport.category_line( 'checks.websiteOnly', 1 ) in output
   assert STINGRAY_BAY_2 in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output
   assert TestPlaces.attractions.CONSERVATION_CAROUSEL not in output


def Test_CheckLists_TestWebsiteImage_ExpectWebPhoto(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ] )
   _install_page(
      monkeypatch,
      _page( [ PageCard( '/tz/splash', SPLASH ) ] )
      + (
         '<a class="col3" href="/tz/stingray">'
         '<img alt="" src="/!/img/pg/attractions/stingray.jpg" />'
         '<div class="col3title">Stingray Bay</div>'
         '<span class="opentxt">Open Daily</span>'
         '</a>'
      ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert 'https://www.torontozoo.com/!/img/pg/attractions/stingray.jpg' in output
   assert STINGRAY_BAY_2 in output


def Test_CheckLists_TestAppOnly_ExpectAppMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( CLIMB, 'https://www.torontozoo.com/tz/gorillaclimb' ),
      ],
   )
   _install_page( monkeypatch, _page( [ PageCard( '/tz/splash', SPLASH ) ] ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert CheckReport.category_line( 'checks.appOnly', 1 ) in output
   assert f'  { CLIMB }' in output
   assert ' · Africa' in output
   assert 'images/details/attractions/gorilla-climb-ropes-course.png' in output
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output


def Test_CheckLists_TestNormalizedNames_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( "Splash's Island", 'https://www.torontozoo.com/tz/other' ),
         AttractionLink( 'TundraAir Ride (Zipline)', 'https://www.torontozoo.com/tz/tundraair' ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tickets/splash', 'Splash-Island' ),
         PageCard( '/tickets/other', 'Splash’s Island' ),
         PageCard( '/tickets/ride', 'TundraAir Ride' ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output


def Test_CheckLists_TestSharedLink_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( FRONT_GATES, FACE_PAINTING_LINK ),
         AttractionLink( TUNDRA, FACE_PAINTING_LINK ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH ),
         PageCard( '/tz/facepainting', FACE_PAINTING_BODY_ART_AND_HENNA ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert FRONT_GATES not in output
   assert TUNDRA not in output
   assert FACE_PAINTING_BODY_ART_AND_HENNA not in output
   assert CheckReport.category_line( 'checks.websiteOnly', 0 ) in output
   assert CheckReport.category_line( 'checks.appOnly', 0 ) in output


def Test_CheckLists_TestDifferentLinkSameName_ExpectMatched(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ AttractionLink( CLIMB, 'https://www.torontozoo.com/tz/gorillaclimb' ) ] )
   _install_page( monkeypatch, _page( [ PageCard( '/tickets/gorillaclimb', CLIMB ) ] ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 0
   assert CLIMB not in output


def Test_CheckLists_TestBothSides_ExpectIssueCount(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( CLIMB, 'https://www.torontozoo.com/tz/gorillaclimb' ),
      ],
   )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH ),
         PageCard( '/tz/stingray', STINGRAY_BAY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 2
   assert output.startswith( f'Attraction list check for { TODAY.isoformat() }.' )
   assert STINGRAY_BAY_2 in output
   assert f'  { CLIMB }' in output


@pytest.mark.parametrize(
   'name',
   sorted( AttractionListing.WEBSITE_ONLY_NAMES ),
)
def Test_CheckLists_TestAllowedWebsiteAttraction_ExpectIgnored(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch,
      name: str ) -> None:
   database = tmp_path / 'animals.db'
   _write_database( database, [ AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ) ] )
   _install_page(
      monkeypatch,
      _page( [
         PageCard( '/tz/splash', SPLASH ),
         PageCard( '/tz/allowed', name ),
         PageCard( '/tz/stingray', STINGRAY_BAY ),
      ] ),
   )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert f'  { name }' not in output
   assert STINGRAY_BAY_2 in output
   assert CheckReport.category_line( 'checks.websiteOnly', 1 ) in output


def Test_CheckLists_TestAllowedAttractionMissingFromWebsite_ExpectAppMiss(
      tmp_path: Path,
      capsys: pytest.CaptureFixture[ str ],
      monkeypatch: pytest.MonkeyPatch ) -> None:
   database = tmp_path / 'animals.db'
   _write_database(
      database,
      [
         AttractionLink( SPLASH, 'https://www.torontozoo.com/tz/splash' ),
         AttractionLink( TestPlaces.exhibits.KIDS_ZOO, 'https://www.torontozoo.com/tz/kidszoo' ),
      ],
   )
   _install_page( monkeypatch, _page( [ PageCard( '/tz/splash', SPLASH ) ] ) )

   result, output = _check( database, TODAY, capsys )

   assert result == 1
   assert '  Kids Zoo' in output
   assert CheckReport.category_line( 'checks.appOnly', 1 ) in output
