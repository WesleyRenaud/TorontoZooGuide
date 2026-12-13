from __future__ import annotations

from api.animals.search.species_exhibit_key import SpeciesExhibitKey
from api.guardians.data_access.guardians_talk_animal_record import GuardiansTalkAnimalRecord
from api.guardians.scheduling.guardians_talk_loop_viewing_spot_index_resolver import GuardiansTalkLoopViewingSpotIndexResolver
from api.walk_graph.domain.attraction_route_stop import AttractionRouteStop
from api.walk_graph.domain.master_route_loop import MasterRouteLoop
from api.walk_graph.domain.master_route_loop import ONE_WAY_LOOP_TRAVERSAL
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference

AFRICAN_LION = 'African Lion'
AFRICAN_PENGUIN = 'African Penguin'
AFRICAN_RAINFOREST_PAVILION = 'African Rainforest Pavilion'
AFRICA_SAVANNA = 'Africa Savanna'
WESTERN_LOWLAND_GORILLA = 'Western Lowland Gorilla'


AFRICA_SAVANNA_LOOP = MasterRouteLoop(
   loop_id='africa_savanna_canadian_domain',
   name=AFRICA_SAVANNA,
   traversal=ONE_WAY_LOOP_TRAVERSAL,
   viewing_spots=[
      ViewingSpotReference(
         species=AFRICAN_LION,
         exhibit=AFRICA_SAVANNA,
         name=None ),
      ViewingSpotReference(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         name='Outdoor' ),
      ViewingSpotReference(
         species=AFRICAN_PENGUIN,
         exhibit=AFRICA_SAVANNA,
         name='Indoor' ),
   ],
)

RAINFOREST_LOOP = MasterRouteLoop(
   loop_id='african_rainforest_giraffe',
   name='African Rainforest',
   traversal=ONE_WAY_LOOP_TRAVERSAL,
   viewing_spots=[
      ViewingSpotReference(
         species=WESTERN_LOWLAND_GORILLA,
         exhibit=AFRICAN_RAINFOREST_PAVILION,
         name='Indoor' ),
   ],
)

PENGUIN_OUTDOOR_LINK = GuardiansTalkAnimalRecord(
   talk_name=AFRICAN_PENGUIN,
   location=AFRICA_SAVANNA,
   species=AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name='Outdoor',
)


def Test_Resolve_TestTalkNameFallback_ExpectMatchingAnimalIndex() -> None:
   loop = MasterRouteLoop(
      loop_id='talk_name_fallback',
      name='Fallback Loop',
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         AttractionRouteStop( name='Conservation Carousel' ),
         ViewingSpotReference(
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
            name=None ),
      ],
   )

   result = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      loop,
      talk_name=AFRICAN_LION,
      talk_location=AFRICA_SAVANNA,
      linked_animals=[] )

   assert result == 1


def Test_Resolve_TestLinkedOutdoorEnclosure_ExpectOutdoorIndex() -> None:
   result = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      AFRICA_SAVANNA_LOOP,
      talk_name=AFRICAN_PENGUIN,
      talk_location=AFRICA_SAVANNA,
      linked_animals=[ PENGUIN_OUTDOOR_LINK ],
   )

   assert result == 1


def Test_Resolve_TestLinkedIndoorGorilla_ExpectIndoorIndex() -> None:
   result = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      RAINFOREST_LOOP,
      talk_name=WESTERN_LOWLAND_GORILLA,
      talk_location=AFRICAN_RAINFOREST_PAVILION,
      linked_animals=[
         GuardiansTalkAnimalRecord(
            talk_name=WESTERN_LOWLAND_GORILLA,
            location=AFRICAN_RAINFOREST_PAVILION,
            species=WESTERN_LOWLAND_GORILLA,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            enclosure_name='Indoor',
         ),
      ],
   )

   assert result == 0


def Test_Resolve_TestNullEnclosureLion_ExpectLionIndex() -> None:
   result = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      AFRICA_SAVANNA_LOOP,
      talk_name=AFRICAN_LION,
      talk_location=AFRICA_SAVANNA,
      linked_animals=[
         GuardiansTalkAnimalRecord(
            talk_name=AFRICAN_LION,
            location=AFRICA_SAVANNA,
            species=AFRICAN_LION,
            exhibit=AFRICA_SAVANNA,
         ),
      ],
   )

   assert result == 0


def Test_Resolve_TestLinkedEnclosureBeforeTalkNameMatch_ExpectOutdoorNotIndoor() -> None:
   index = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      AFRICA_SAVANNA_LOOP,
      talk_name=AFRICAN_PENGUIN,
      talk_location=AFRICA_SAVANNA,
      linked_animals=[ PENGUIN_OUTDOOR_LINK ],
   )

   indoor_index = GuardiansTalkLoopViewingSpotIndexResolver.resolve(
      AFRICA_SAVANNA_LOOP,
      talk_name=AFRICAN_PENGUIN,
      talk_location=AFRICA_SAVANNA,
      linked_animals=[
         GuardiansTalkAnimalRecord(
            talk_name=AFRICAN_PENGUIN,
            location=AFRICA_SAVANNA,
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            enclosure_name='Indoor',
         ),
      ],
   )

   assert index == 1
   assert indoor_index == 2
   assert index != indoor_index


def Test_SpeciesExhibitKey_TestLinkedAnimal_ExpectKey() -> None:
   result = PENGUIN_OUTDOOR_LINK.species_exhibit_key()

   assert result == SpeciesExhibitKey.from_values(
      AFRICAN_PENGUIN,
      AFRICA_SAVANNA )
