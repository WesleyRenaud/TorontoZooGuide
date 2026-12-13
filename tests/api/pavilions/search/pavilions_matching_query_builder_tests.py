from __future__ import annotations

from api.models.pavilion import Pavilion
from api.pavilions.search.pavilions_matching_query_builder import PavilionsMatchingQueryBuilder

AMERICAS_PAVILION = 'Americas Pavilion'
AUSTRALASIA_PAVILION = 'Australasia Pavilion'

def Test_Build_TestMatchingQuery_ExpectMatchingPavilionOnly() -> None:
   americas = Pavilion( AMERICAS_PAVILION, 'Americas' )
   australasia = Pavilion( AUSTRALASIA_PAVILION, 'Australasia' )
   pavilions = [ americas, australasia ]
   query = 'americas'

   matches = PavilionsMatchingQueryBuilder.build( pavilions, query )

   assert [ pavilion.name for pavilion in matches ] == [ americas.name ]


def Test_Build_TestEmptyQuery_ExpectAllPavilionsSortedByName() -> None:
   americas = Pavilion( AMERICAS_PAVILION, 'Americas' )
   australasia = Pavilion( AUSTRALASIA_PAVILION, 'Australasia' )
   pavilions = [ americas, australasia ]
   query = ''

   matches = PavilionsMatchingQueryBuilder.build( pavilions, query )

   assert [ pavilion.name for pavilion in matches ] == [
      americas.name,
      australasia.name,
   ]
