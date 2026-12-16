from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.guardians.search.guardians_talks_matching_query_builder import GuardiansTalksMatchingQueryBuilder
from api.models.guardians_talk import GuardiansTalk

ARCTIC_WOLF = 'Arctic Wolf'
AUSTRALASIA_PAVILION = TestPlaces.exhibits.AUSTRALASIA_PAVILION
KOMODO_DRAGON = 'Komodo Dragon'
TUNDRA_TREK = TestPlaces.exhibits.TUNDRA_TREK

def Test_Build_TestMatchingQuery_ExpectMatchingTalkOnly() -> None:
   komodo_dragon = GuardiansTalk( KOMODO_DRAGON, AUSTRALASIA_PAVILION, 0, 0 )
   arctic_wolf = GuardiansTalk( ARCTIC_WOLF, TUNDRA_TREK, 0, 0 )
   guardians_talks = [ komodo_dragon, arctic_wolf ]
   query = 'komodo'

   matches = GuardiansTalksMatchingQueryBuilder.build( guardians_talks, query )

   assert [ talk.name for talk in matches ] == [ komodo_dragon.name ]


def Test_Build_TestEmptyQuery_ExpectAllTalks() -> None:
   komodo_dragon = GuardiansTalk( KOMODO_DRAGON, AUSTRALASIA_PAVILION, 0, 0 )
   arctic_wolf = GuardiansTalk( ARCTIC_WOLF, TUNDRA_TREK, 0, 0 )
   guardians_talks = [ komodo_dragon, arctic_wolf ]
   query = ''

   matches = GuardiansTalksMatchingQueryBuilder.build( guardians_talks, query )

   assert [ talk.name for talk in matches ] == [
      komodo_dragon.name,
      arctic_wolf.name,
   ]
