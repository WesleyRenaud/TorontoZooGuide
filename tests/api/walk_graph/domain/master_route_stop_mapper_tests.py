from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.shared.enums import ScheduleItemKind
from api.walk_graph.domain.attraction_route_stop import AttractionRouteStop
from api.walk_graph.domain.master_route_stop_mapper import MasterRouteStopMapper
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference

AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
KANGAROO_WALK_THRU = TestPlaces.attractions.KANGAROO_WALK_THRU
WESTERN_GREY_KANGAROO = TestPlaces.animals.WESTERN_GREY_KANGAROO

def Test_MapRecord_TestAnimalAndAttraction_ExpectKindPrefixedKeys() -> None:
   animal = MasterRouteStopMapper.map_record( {
      'kind': 'animal',
      'key': [ WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR, None ],
   } )
   attraction = MasterRouteStopMapper.map_record( {
      'kind': 'attraction',
      'key': [ KANGAROO_WALK_THRU ],
   } )

   assert isinstance( animal, ViewingSpotReference )
   assert animal.kind == ScheduleItemKind.ANIMAL
   assert animal.species == WESTERN_GREY_KANGAROO
   assert animal.exhibit == AUSTRALASIA_OUTDOOR
   assert animal.name is None
   assert animal.master_route_key() == (
      ScheduleItemKind.ANIMAL,
      WESTERN_GREY_KANGAROO,
      AUSTRALASIA_OUTDOOR,
      None,
   )

   assert isinstance( attraction, AttractionRouteStop )
   assert attraction.kind == ScheduleItemKind.ATTRACTION
   assert attraction.name == KANGAROO_WALK_THRU
   assert attraction.master_route_key() == (
      ScheduleItemKind.ATTRACTION,
      KANGAROO_WALK_THRU,
   )


def Test_MapRecord_TestMissingKind_ExpectValueError() -> None:
   with pytest.raises( ValueError, match='kind' ):
      MasterRouteStopMapper.map_record( {
         'key': [ WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR, None ],
      } )


def Test_MapRecord_TestMissingKey_ExpectValueError() -> None:
   with pytest.raises( ValueError, match='key' ):
      MasterRouteStopMapper.map_record( {
         'kind': 'animal',
         'species': WESTERN_GREY_KANGAROO,
         'exhibit': AUSTRALASIA_OUTDOOR,
         'name': None,
      } )


def Test_MapRecord_TestWrongKeyLength_ExpectValueError() -> None:
   with pytest.raises( ValueError, match='length' ):
      MasterRouteStopMapper.map_record( {
         'kind': 'animal',
         'key': [ WESTERN_GREY_KANGAROO, AUSTRALASIA_OUTDOOR ],
      } )

   with pytest.raises( ValueError, match='length' ):
      MasterRouteStopMapper.map_record( {
         'kind': 'attraction',
         'key': [ TestPlaces.attractions.SPLASH_ISLAND, 'extra' ],
      } )


def Test_MapRecord_TestUnknownKind_ExpectValueError() -> None:
   with pytest.raises( ValueError, match='Unknown master-route stop kind' ):
      MasterRouteStopMapper.map_record( {
         'kind': 'entrance',
         'key': [ 'Main Entrance' ],
      } )
