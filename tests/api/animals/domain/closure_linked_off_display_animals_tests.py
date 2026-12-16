from __future__ import annotations

from datetime import date

from api_test_support.test_places import TestPlaces

from api.animals.domain.animal_species_exhibit import AnimalSpeciesExhibit
from api.animals.domain.closure_linked_off_display_animal import ClosureLinkedOffDisplayAnimal
from api.animals.domain.closure_linked_off_display_animals import ClosureLinkedOffDisplayAnimals

INDO_MALAYA_PAVILION = TestPlaces.exhibits.INDO_MALAYA_PAVILION
SUMATRAN_ORANGUTAN = TestPlaces.animals.SUMATRAN_ORANGUTAN
WHITE_HANDED_GIBBON = 'White-Handed Gibbon'

ORANGUTAN_UPDATE = 'Indoor Orangutan Habitat Closure'
ORANGUTAN_START = date( 2026, 5, 13 )
EURASIA_UPDATE = 'Eurasia Loop Partial Closure'
EURASIA_START = date( 2026, 5, 3 )


def _animal( species: str, title: str, start: date ) -> ClosureLinkedOffDisplayAnimal:
   return ClosureLinkedOffDisplayAnimal(
      species=species,
      exhibit=INDO_MALAYA_PAVILION,
      end=date( 2026, 11, 9 ),
      closure_update_title=title,
      closure_update_start=start,
      viewing_scope='',
   )


def Test_Groups_TestTwoClosures_ExpectOneGroupPerUpdate() -> None:
   orangutan = _animal( SUMATRAN_ORANGUTAN, ORANGUTAN_UPDATE, ORANGUTAN_START )
   gibbon = _animal( WHITE_HANDED_GIBBON, ORANGUTAN_UPDATE, ORANGUTAN_START )
   panda = _animal( TestPlaces.animals.RED_PANDA, EURASIA_UPDATE, EURASIA_START )

   groups = ClosureLinkedOffDisplayAnimals.groups( [ orangutan, gibbon, panda ] )

   assert groups == [
      ClosureLinkedOffDisplayAnimals(
         title=ORANGUTAN_UPDATE,
         start=ORANGUTAN_START,
         animals=[ orangutan, gibbon ],
      ),
      ClosureLinkedOffDisplayAnimals(
         title=EURASIA_UPDATE,
         start=EURASIA_START,
         animals=[ panda ],
      ),
   ]
   assert groups[ 0 ].enclosures() == [
      AnimalSpeciesExhibit( species=SUMATRAN_ORANGUTAN, exhibit=INDO_MALAYA_PAVILION ),
      AnimalSpeciesExhibit( species=WHITE_HANDED_GIBBON, exhibit=INDO_MALAYA_PAVILION ),
   ]
