from __future__ import annotations

from api_test_support.test_places import TestPlaces

from api.animals.search.species_exhibit_key_builder import SpeciesExhibitKeyBuilder
from api.models.animal import Animal

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
MASAI_GIRAFFE = TestPlaces.animals.MASAI_GIRAFFE

def Test_FromAnimal_TestAnimal_ExpectNormalizedKey() -> None:
   animal = Animal( species=MASAI_GIRAFFE, exhibit=AFRICA_SAVANNA )

   key = SpeciesExhibitKeyBuilder.from_animal( animal )

   assert key == SpeciesExhibitKeyBuilder.from_values( animal.species, animal.exhibit )


def Test_AnyLinkedIn_TestOverlappingKeys_ExpectTrue() -> None:
   linked = SpeciesExhibitKeyBuilder.from_values( TestPlaces.animals.AFRICAN_LION, AFRICA_SAVANNA )
   animal_keys = [
      SpeciesExhibitKeyBuilder.from_values( MASAI_GIRAFFE, AFRICA_SAVANNA ),
      linked,
   ]
   linked_animals = [ linked ]

   result = SpeciesExhibitKeyBuilder.any_linked_in( animal_keys, linked_animals )

   assert result is True


def Test_AnyLinkedIn_TestNoOverlap_ExpectFalse() -> None:
   animal_keys = [
      SpeciesExhibitKeyBuilder.from_values( MASAI_GIRAFFE, AFRICA_SAVANNA ),
   ]
   linked_animals = [
      SpeciesExhibitKeyBuilder.from_values(
         TestPlaces.animals.WESTERN_LOWLAND_GORILLA,
         TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION ),
   ]

   result = SpeciesExhibitKeyBuilder.any_linked_in( animal_keys, linked_animals )

   assert result is False
