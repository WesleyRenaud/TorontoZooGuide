from __future__ import annotations

from api.animals.search.species_exhibit_key_builder import SpeciesExhibitKeyBuilder
from api.models.animal import Animal

AFRICA_SAVANNA = 'Africa Savanna'
MASAI_GIRAFFE = 'Masai Giraffe'

def Test_FromAnimal_TestAnimal_ExpectNormalizedKey() -> None:
   animal = Animal( species=MASAI_GIRAFFE, exhibit=AFRICA_SAVANNA )

   key = SpeciesExhibitKeyBuilder.from_animal( animal )

   assert key == SpeciesExhibitKeyBuilder.from_values( animal.species, animal.exhibit )


def Test_AnyLinkedIn_TestOverlappingKeys_ExpectTrue() -> None:
   linked = SpeciesExhibitKeyBuilder.from_values( 'African Lion', AFRICA_SAVANNA )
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
         'Western Lowland Gorilla',
         'African Rainforest Pavilion' ),
   ]

   result = SpeciesExhibitKeyBuilder.any_linked_in( animal_keys, linked_animals )

   assert result is False
