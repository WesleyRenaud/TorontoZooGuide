from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.attractions.search.attractions_matching_query_builder import AttractionsMatchingQueryBuilder
from api.models.attraction import Attraction


CAROUSEL_NAME = TestPlaces.attractions.CONSERVATION_CAROUSEL
ZOOMOBILE_NAME = TestPlaces.transportation.ZOOMMOBILE
SEARCH_QUERY = 'carousel'


def _attraction( name: str ) -> Attraction:
   return Attraction(
      name=name,
      free_with_admission=True )


def Test_Build_TestMatchingQuery_ExpectMatchingAttractionsOnly() -> None:
   carousel = _attraction( CAROUSEL_NAME )
   zoomobile = _attraction( ZOOMOBILE_NAME )
   attractions = [ carousel, zoomobile ]

   matches = AttractionsMatchingQueryBuilder.build( attractions, SEARCH_QUERY )

   assert [ attraction.name for attraction in matches ] == [ carousel.name ]
