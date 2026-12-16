from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference
from api.walk_graph.domain.viewing_spot_reference_mapper import ViewingSpotReferenceMapper

AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
SPECIES_AND_EXHIBIT = 'species and exhibit'
WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO

def Test_MapRecord_TestValidAnimal_ExpectViewingSpotReference() -> None:
   species = WESTERN_GREY_KANGAROO
   exhibit = AUSTRALASIA_OUTDOOR
   name = 'Savanna Overlook'
   record = {
      'kind': 'animal',
      'key': [ species, exhibit, name ],
   }

   reference = ViewingSpotReferenceMapper.map_record( record )

   assert isinstance( reference, ViewingSpotReference )
   assert reference.species == species
   assert reference.exhibit == exhibit
   assert reference.name == name


def Test_MapRecord_TestWrongKind_ExpectValueError() -> None:
   record = {
      'kind': 'attraction',
      'key': [ WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR, None ],
   }

   with pytest.raises( ValueError, match='animal master-route stop kind' ):
      ViewingSpotReferenceMapper.map_record( record )


def Test_MapRecord_TestNonListKey_ExpectValueError() -> None:
   record = {
      'kind': 'animal',
      'key': WESTERN_GREY_KANGAROO,
   }

   with pytest.raises( ValueError, match='list' ):
      ViewingSpotReferenceMapper.map_record( record )


def Test_MapRecord_TestMissingSpecies_ExpectValueError() -> None:
   record = {
      'kind': 'animal',
      'key': [ '   ', AUSTRALASIA_OUTDOOR, None ],
   }

   with pytest.raises( ValueError, match=SPECIES_AND_EXHIBIT ):
      ViewingSpotReferenceMapper.map_record( record )


def Test_MapRecord_TestMissingExhibit_ExpectValueError() -> None:
   record = {
      'kind': 'animal',
      'key': [ WESTERN_GREY_KANGAROO, '   ', None ],
   }

   with pytest.raises( ValueError, match=SPECIES_AND_EXHIBIT ):
      ViewingSpotReferenceMapper.map_record( record )
