from __future__ import annotations

from datetime import date

from api_test_support.sqlite_row import make_row
from api_test_support.test_places import TestPlaces

from api.animals.data_access.closure_linked_off_display_animal_mapper import ClosureLinkedOffDisplayAnimalMapper
from api.animals.domain.closure_linked_off_display_animal import ClosureLinkedOffDisplayAnimal
from api.shared.date_values import DateValues


SPECIES = TestPlaces.animals.SUMATRAN_ORANGUTAN
EXHIBIT = TestPlaces.exhibits.INDO_MALAYA_PAVILION
TITLE = 'Indoor Orangutan Habitat Closure'


def Test_MapRecords_TestRow_ExpectClosureLinkedAnimal() -> None:
   row = make_row( {
      'SPECIES': SPECIES,
      'EXHIBIT': EXHIBIT,
      'OFF_DISPLAY_END': DateValues.date_key_string( date( 2026, 11, 9 ) ),
      'CLOSURE_UPDATE_TITLE': TITLE,
      'CLOSURE_UPDATE_START': DateValues.date_key_string( date( 2026, 5, 13 ) ),
      'VIEWING_SCOPE': TestPlaces.enclosures.INDOOR,
   } )

   records = ClosureLinkedOffDisplayAnimalMapper.map_records( [ row ] )

   assert records == [
      ClosureLinkedOffDisplayAnimal(
         species=SPECIES,
         exhibit=EXHIBIT,
         end=date( 2026, 11, 9 ),
         closure_update_title=TITLE,
         closure_update_start=date( 2026, 5, 13 ),
         viewing_scope=TestPlaces.enclosures.INDOOR ),
   ]
