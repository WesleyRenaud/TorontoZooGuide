from __future__ import annotations

from api_test_support.test_places import TestPlaces

from tools.checks.exhibit_detail_image import ExhibitDetailImage


def Test_Source_TestMayanTemple_ExpectExhibitIcon() -> None:
   assert ExhibitDetailImage.source( TestPlaces.exhibits.AMERICAS_OUTDOOR_MAYAN_TEMPLE_RUINS ) == (
      'images/details/exhibits/americas-outdoor-mayan-temple-ruins.png'
   )


def Test_Source_TestCanadianDomain_ExpectRegionIcon() -> None:
   assert ExhibitDetailImage.source( TestPlaces.exhibits.CANADIAN_DOMAIN ) == (
      'images/details/regions/canadian-domain.png'
   )
