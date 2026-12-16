from __future__ import annotations

from urllib.parse import quote

from api_test_support.test_places import TestPlaces
import pytest

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.app_string_provider import AppStringProvider
from tools.checks.animal_catalogue import AnimalCatalogue
from tools.checks.check_exit_code import CheckExitCode
from tools.checks.website_page import WebsitePage


LION = TestPlaces.animals.AFRICAN_LION


def _page( names: list[ str ], exhibit: str = TestPlaces.exhibits.AFRICA_SAVANNA ) -> str:
   parts = [ f'<h1>{ exhibit }</h1><a href="/animals/africa">Africa</a>' ]

   for name in names:
      href = quote( name, safe='' )
      parts.append( f'<a href="/animals/{ href }" class="thm"></a>' )

   return ''.join( parts )


def Test_SameName_TestWebsiteHerdAlias_ExpectWoodBison() -> None:
   assert AnimalCatalogue.same_name( 'Wood bison - female herd', 'Wood Bison' )


def Test_SameName_TestDifferentSpecies_ExpectDifferent() -> None:
   assert not AnimalCatalogue.same_name( LION, TestPlaces.animals.SUMATRAN_ORANGUTAN )


def Test_ParseWebsiteAnimals_TestHeadingWithBreak_ExpectExhibitName() -> None:
   page = _page( [ LION ], 'Americas Outdoor<br />Mayan Temple Ruins' )

   listings = AnimalCatalogue.parse_website_animals( page )

   assert listings == [
      AnimalSpeciesExhibit(
         species=LION,
         exhibit=TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS,
      ),
   ]


def Test_ParseWebsiteAnimals_TestThumbnail_ExpectWebsiteImage() -> None:
   href = quote( LION, safe='' )
   page = (
      '<h1>Africa Savanna</h1>'
      f'<a href="/animals/{ href }" class="thm">'
      '<div class="thm-img" style="background-image:url(\'/img/640/lion.jpg\');"></div>'
      '</a>'
   )

   listings = AnimalCatalogue.parse_website_animals( page )

   assert listings[ 0 ].image == 'https://www.torontozoo.com/img/640/lion.jpg'


def Test_FetchWebsiteAnimals_TestRegionPages_ExpectEveryRegionParsed(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr( WebsitePage, 'fetch_text', lambda url: _page( [ LION ] ) )

   animals = AnimalCatalogue.fetch_website_animals()

   assert len( animals ) == len( AnimalCatalogue.WEBSITE_REGION_PATHS )


def Test_FetchWebsiteAnimals_TestRegionWithoutAnimals_ExpectMessageAndExitCode2(
      monkeypatch: pytest.MonkeyPatch,
      capsys: pytest.CaptureFixture[ str ] ) -> None:
   url = WebsitePage.url( f'{ AnimalCatalogue.PAGE }/{ AnimalCatalogue.WEBSITE_REGION_PATHS[ 0 ] }' )
   monkeypatch.setattr( WebsitePage, 'fetch_text', lambda fetched_url: '<p>Unavailable</p>' )

   with pytest.raises( SystemExit ) as exit_info:
      AnimalCatalogue.fetch_website_animals()

   assert exit_info.value.code == CheckExitCode.COULD_NOT_FINISH
   assert capsys.readouterr().err == AppStringProvider.format(
      'checks.couldNotReadAnimalPage',
      url=url,
   ) + '\n'
