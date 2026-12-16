from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.data_access.itinerary_attraction_record import ItineraryAttractionRecord
from api.itinerary.data_access.itinerary_transportation_record import ItineraryTransportationRecord
from api.itinerary.routing.transportation_walk_node_resolver import TransportationWalkNodeResolver
from api.itinerary.scheduling.bulk.loop_schedule_unit_builder import LoopScheduleUnitBuilder
from api.itinerary.scheduling.bulk.master_route_loop_animal_grouper import MasterRouteLoopAnimalGrouper
from api.itinerary.scheduling.bulk.master_route_loop_stop_grouper import MasterRouteLoopStopGrouper
from api.shared.enums.position import Position
from api.walk_graph.domain.animal_master_route_stop_key import AnimalMasterRouteStopKey
from api.walk_graph.domain.attraction_route_stop import AttractionRouteStop
from api.walk_graph.domain.map_location_kind import MapLocationKind
from api.walk_graph.domain.map_location_walk_node import MapLocationWalkNode
from api.walk_graph.domain.master_route_loop import MasterRouteLoop
from api.walk_graph.domain.master_route_loop import ONE_WAY_LOOP_TRAVERSAL
from api.walk_graph.domain.master_route_loop import TWO_WAY_LOOP_TRAVERSAL
from api.walk_graph.domain.master_route_stop_key_builder import MasterRouteStopKeyBuilder
from api.walk_graph.domain.viewing_spot_name_key import ViewingSpotNameKey
from api.walk_graph.domain.viewing_spot_reference import ViewingSpotReference
from api.walk_graph.map_location_walk_node_lookup import MapLocationWalkNodeLookup
from api.walk_graph.master_route_provider import MasterRouteProvider
from api.walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver

AFRICAN_LION_2 = TestPlaces.animals.AFRICAN_LION
AFRICAN_PENGUIN = TestPlaces.animals.AFRICAN_PENGUIN
AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
AMUR_TIGER = TestPlaces.animals.AMUR_TIGER
AUSTRALASIA_OUTDOOR = TestPlaces.exhibits.AUSTRALASIA_OUTDOOR
AUSTRALASIA_PAVILION = TestPlaces.exhibits.AUSTRALASIA_PAVILION
EURASIA_WILDS = TestPlaces.exhibits.EURASIA_WILDS
GREATER_KUDU = 'Greater Kudu'
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
HIGHLAND_CATTLE_2 = 'Highland Cattle'
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR
KANGAROO_WALK_THRU_2 = TestPlaces.attractions.KANGAROO_WALK_THRU
KESHO_PARK_OFFSHOOT = 'Kesho Park Offshoot'
MARABOU_STORK = TestPlaces.animals.MARABOU_STORK
MASAI_GIRAFFE_2 = TestPlaces.animals.MASAI_GIRAFFE
SAVANNA_OVERLOOK = 'Savanna Overlook'
SOUTHERN_GROUND_HORNBILL = 'Southern Ground Hornbill'
UNKNOWN_ANIMAL_2 = 'Unknown Animal'
WESTERN_GREY_KANGAROO_2 = TestPlaces.animals.WESTERN_GREY_KANGAROO
WEST_CAUCASIAN_TUR_2 = 'West Caucasian Tur'
WHITE_HEADED_VULTURE = 'White-Headed Vulture'
WHITE_RHINO_VIEWING = 'White Rhino Viewing'

def _animal_record(
      *,
      species: str,
      exhibit: str,
      enclosure_name: str | None = None ) -> ItineraryAnimalRecord:
   return ItineraryAnimalRecord(
      species=species,
      exhibit=exhibit,
      enclosure_name=enclosure_name,
      old_likelihood=None,
      new_likelihood=100,
   )

def _stop_key( animal: ItineraryAnimalRecord ) -> AnimalMasterRouteStopKey:
   return animal.master_route_stop_key()

KOOKABURRA = _animal_record(
   species='Kookaburra',
   exhibit=AUSTRALASIA_PAVILION,
   enclosure_name=TestPlaces.enclosures.INDOOR,
)
INDO_CHEETAH = _animal_record(
   species=TestPlaces.animals.CHEETAH,
   exhibit=INDO_MALAYA_OUTDOOR,
)
AUSTRALASIA_TIGER = _animal_record(
   species=AMUR_TIGER,
   exhibit=EURASIA_WILDS,
)
WESTERN_GREY_KANGAROO = _animal_record(
   species=WESTERN_GREY_KANGAROO_2,
   exhibit=AUSTRALASIA_OUTDOOR,
)
KANGAROO_WALK_THRU = ItineraryAttractionRecord(
   attraction=KANGAROO_WALK_THRU_2,
   old_likelihood=None,
   new_likelihood=100,
)
KANGAROO_WALK_THRU_STOP_KEY = MasterRouteStopKeyBuilder.attraction( KANGAROO_WALK_THRU_2 )
HIGHLAND_CATTLE = _animal_record(
   species=HIGHLAND_CATTLE_2,
   exhibit=EURASIA_WILDS,
)
WEST_CAUCASIAN_TUR = _animal_record(
   species=WEST_CAUCASIAN_TUR_2,
   exhibit=EURASIA_WILDS,
)
AFRICAN_LION = _animal_record(
   species=AFRICAN_LION_2,
   exhibit=AFRICA_SAVANNA,
)
AFRICA_PENGUIN = _animal_record(
   species=AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)
AFRICA_CHEETAH = _animal_record(
   species=TestPlaces.animals.CHEETAH,
   exhibit=AFRICA_SAVANNA,
)
WARTHOG = _animal_record(
   species='Warthog',
   exhibit=AFRICA_SAVANNA,
)
MASAI_GIRAFFE = _animal_record(
   species=MASAI_GIRAFFE_2,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)
OSTRICH = _animal_record(
   species='Ostrich',
   exhibit=AFRICA_SAVANNA,
)
OSTRICH_WHITE_RHINO_VIEWING = _animal_record(
   species='Ostrich',
   exhibit=AFRICA_SAVANNA,
   enclosure_name=WHITE_RHINO_VIEWING,
)
OSTRICH_KESHO_PARK_OFFSHOOT = _animal_record(
   species='Ostrich',
   exhibit=AFRICA_SAVANNA,
   enclosure_name=KESHO_PARK_OFFSHOOT,
)
ZEBRA = _animal_record(
   species=GREVY_S_ZEBRA,
   exhibit=AFRICA_SAVANNA,
)
ZEBRA_SAVANNA_GRASSLANDS = _animal_record(
   species=GREVY_S_ZEBRA,
   exhibit=AFRICA_SAVANNA,
   enclosure_name='Savanna Grasslands',
)
MARABOU_WHITE_RHINO_VIEWING = _animal_record(
   species=MARABOU_STORK,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=WHITE_RHINO_VIEWING,
)
MARABOU_PAVILION_SAVANNA_OVERLOOK = _animal_record(
   species=MARABOU_STORK,
   exhibit=AFRICAN_RAINFOREST_PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
GREATER_KUDU_PAVILION_SAVANNA_OVERLOOK = _animal_record(
   species=GREATER_KUDU,
   exhibit=AFRICAN_RAINFOREST_PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
SOUTHERN_GROUND_HORNBILL_PAVILION_SAVANNA_OVERLOOK = _animal_record(
   species=SOUTHERN_GROUND_HORNBILL,
   exhibit=AFRICAN_RAINFOREST_PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
WHITE_HEADED_VULTURE_PAVILION_SAVANNA_OVERLOOK = _animal_record(
   species=WHITE_HEADED_VULTURE,
   exhibit=AFRICAN_RAINFOREST_PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
UNKNOWN_ANIMAL = _animal_record(
   species=UNKNOWN_ANIMAL_2,
   exhibit='Nowhere',
)

WALK_NODE_IDS = {
   ( 'Kookaburra', AUSTRALASIA_PAVILION, TestPlaces.enclosures.INDOOR ): 'n-kookaburra',
   ( TestPlaces.animals.CHEETAH, INDO_MALAYA_OUTDOOR, None ): 'n-indo-cheetah',
   ( AMUR_TIGER, EURASIA_WILDS, None ): 'n-tiger',
   ( WESTERN_GREY_KANGAROO_2, AUSTRALASIA_OUTDOOR, None ): 'n-kangaroo',
   ( HIGHLAND_CATTLE_2, EURASIA_WILDS, None ): 'n-highland',
   ( WEST_CAUCASIAN_TUR_2, EURASIA_WILDS, None ): 'n-tur',
   ( AFRICAN_LION_2, AFRICA_SAVANNA, None ): 'n-lion',
   ( AFRICAN_PENGUIN, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ): 'n-penguin',
   ( TestPlaces.animals.CHEETAH, AFRICA_SAVANNA, None ): 'n-africa-cheetah',
   ( 'Warthog', AFRICA_SAVANNA, None ): 'n-warthog',
   ( MASAI_GIRAFFE_2, AFRICA_SAVANNA, TestPlaces.enclosures.OUTDOOR ): 'n-giraffe',
   ( 'Ostrich', AFRICA_SAVANNA, None ): 'n-ostrich',
   ( 'Ostrich', AFRICA_SAVANNA, WHITE_RHINO_VIEWING ): 'n-ostrich-white-rhino',
   ( 'Ostrich', AFRICA_SAVANNA, KESHO_PARK_OFFSHOOT ): 'n-ostrich-kesho',
   ( GREVY_S_ZEBRA, AFRICA_SAVANNA, None ): 'n-zebra',
   ( MARABOU_STORK, AFRICA_SAVANNA, WHITE_RHINO_VIEWING ): 'n-marabou-white-rhino',
   ( MARABOU_STORK, AFRICAN_RAINFOREST_PAVILION, SAVANNA_OVERLOOK ): 'n-marabou-overlook',
   ( GREATER_KUDU, AFRICAN_RAINFOREST_PAVILION, SAVANNA_OVERLOOK ): 'n-kudu-overlook',
   ( SOUTHERN_GROUND_HORNBILL, AFRICAN_RAINFOREST_PAVILION, SAVANNA_OVERLOOK ): 'n-hornbill-overlook',
   ( WHITE_HEADED_VULTURE, AFRICAN_RAINFOREST_PAVILION, SAVANNA_OVERLOOK ): 'n-vulture-overlook',
   ( UNKNOWN_ANIMAL_2, 'Nowhere', None ): 'n-unknown',
}

LOOPS_BY_ID = {
   'australasia': MasterRouteLoop(
      loop_id='australasia',
      name='Australasia',
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species='Kookaburra',
            exhibit=AUSTRALASIA_PAVILION,
            name=TestPlaces.enclosures.INDOOR ),
         ViewingSpotReference(
            species=WESTERN_GREY_KANGAROO_2,
            exhibit=AUSTRALASIA_OUTDOOR,
            name=None ),
         AttractionRouteStop( name=KANGAROO_WALK_THRU_2 ),
         ViewingSpotReference(
            species=AMUR_TIGER,
            exhibit=EURASIA_WILDS,
            name=None ),
      ] ),
   'indo_malaya': MasterRouteLoop(
      loop_id='indo_malaya',
      name='Indo-Malaya',
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=TestPlaces.animals.CHEETAH,
            exhibit=INDO_MALAYA_OUTDOOR,
            name=None ),
      ] ),
   'eurasia_wilds': MasterRouteLoop(
      loop_id='eurasia_wilds',
      name=EURASIA_WILDS,
      traversal=TWO_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=HIGHLAND_CATTLE_2,
            exhibit=EURASIA_WILDS,
            name=None ),
         ViewingSpotReference(
            species=WEST_CAUCASIAN_TUR_2,
            exhibit=EURASIA_WILDS,
            name=None ),
      ] ),
   'africa_savanna_canadian_domain': MasterRouteLoop(
      loop_id='africa_savanna_canadian_domain',
      name=AFRICA_SAVANNA,
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=AFRICAN_LION_2,
            exhibit=AFRICA_SAVANNA,
            name=None ),
         ViewingSpotReference(
            species=AFRICAN_PENGUIN,
            exhibit=AFRICA_SAVANNA,
            name=TestPlaces.enclosures.OUTDOOR ),
         ViewingSpotReference(
            species='Ostrich',
            exhibit=AFRICA_SAVANNA,
            name=None ),
         ViewingSpotReference(
            species=GREVY_S_ZEBRA,
            exhibit=AFRICA_SAVANNA,
            name=None ),
         ViewingSpotReference(
            species=TestPlaces.animals.CHEETAH,
            exhibit=AFRICA_SAVANNA,
            name=None ),
         ViewingSpotReference(
            species='Ostrich',
            exhibit=AFRICA_SAVANNA,
            name=WHITE_RHINO_VIEWING ),
         ViewingSpotReference(
            species='Ostrich',
            exhibit=AFRICA_SAVANNA,
            name=KESHO_PARK_OFFSHOOT ),
         ViewingSpotReference(
            species=MARABOU_STORK,
            exhibit=AFRICA_SAVANNA,
            name=WHITE_RHINO_VIEWING ),
         ViewingSpotReference(
            species='Warthog',
            exhibit=AFRICA_SAVANNA,
            name=None ),
      ] ),
   'african_rainforest_giraffe': MasterRouteLoop(
      loop_id='african_rainforest_giraffe',
      name='African Rainforest Pavilion + Giraffe',
      traversal=TWO_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=MASAI_GIRAFFE_2,
            exhibit=AFRICA_SAVANNA,
            name=TestPlaces.enclosures.OUTDOOR ),
      ] ),
   'african_rainforest': MasterRouteLoop(
      loop_id='african_rainforest',
      name=AFRICAN_RAINFOREST_PAVILION,
      traversal=ONE_WAY_LOOP_TRAVERSAL,
      viewing_spots=[
         ViewingSpotReference(
            species=GREATER_KUDU,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            name=SAVANNA_OVERLOOK ),
         ViewingSpotReference(
            species=MARABOU_STORK,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            name=SAVANNA_OVERLOOK ),
         ViewingSpotReference(
            species=SOUTHERN_GROUND_HORNBILL,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            name=SAVANNA_OVERLOOK ),
         ViewingSpotReference(
            species=WHITE_HEADED_VULTURE,
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            name=SAVANNA_OVERLOOK ),
         ViewingSpotReference(
            species='Ostrich',
            exhibit=AFRICAN_RAINFOREST_PAVILION,
            name=SAVANNA_OVERLOOK ),
      ] ),
}

LOOP_ID_BY_STOP_KEY = {
   _stop_key( KOOKABURRA ): 'australasia',
   _stop_key( INDO_CHEETAH ): 'indo_malaya',
   _stop_key( AUSTRALASIA_TIGER ): 'australasia',
   _stop_key( WESTERN_GREY_KANGAROO ): 'australasia',
   KANGAROO_WALK_THRU_STOP_KEY: 'australasia',
   _stop_key( HIGHLAND_CATTLE ): 'eurasia_wilds',
   _stop_key( WEST_CAUCASIAN_TUR ): 'eurasia_wilds',
   _stop_key( AFRICAN_LION ): 'africa_savanna_canadian_domain',
   _stop_key( AFRICA_PENGUIN ): 'africa_savanna_canadian_domain',
   _stop_key( AFRICA_CHEETAH ): 'africa_savanna_canadian_domain',
   _stop_key( OSTRICH ): 'africa_savanna_canadian_domain',
   _stop_key( OSTRICH_WHITE_RHINO_VIEWING ): 'africa_savanna_canadian_domain',
   _stop_key( OSTRICH_KESHO_PARK_OFFSHOOT ): 'africa_savanna_canadian_domain',
   _stop_key( ZEBRA ): 'africa_savanna_canadian_domain',
   _stop_key( MARABOU_WHITE_RHINO_VIEWING ): 'africa_savanna_canadian_domain',
   _stop_key( WARTHOG ): 'africa_savanna_canadian_domain',
   _stop_key( MASAI_GIRAFFE ): 'african_rainforest_giraffe',
   _stop_key( MARABOU_PAVILION_SAVANNA_OVERLOOK ): 'african_rainforest',
   _stop_key( GREATER_KUDU_PAVILION_SAVANNA_OVERLOOK ): 'african_rainforest',
   _stop_key( SOUTHERN_GROUND_HORNBILL_PAVILION_SAVANNA_OVERLOOK ): 'african_rainforest',
   _stop_key( WHITE_HEADED_VULTURE_PAVILION_SAVANNA_OVERLOOK ): 'african_rainforest',
}

LOOP_SIDE_CLUSTER_ID_BY_LOOP_ID = {
   'australasia': 'north',
   'indo_malaya': 'south',
   'eurasia_wilds': 'north',
   'africa_savanna_canadian_domain': 'south',
   'african_rainforest_giraffe': 'south',
   'african_rainforest': 'south',
}

LOOP_INDEX_IN_SIDE_CLUSTER_BY_LOOP_ID = {
   'australasia': 0,
   'indo_malaya': 1,
   'eurasia_wilds': 2,
   'africa_savanna_canadian_domain': 3,
   'african_rainforest_giraffe': 4,
   'african_rainforest': 5,
}

ROUTE_INDEX_BY_STOP_KEY = {
   _stop_key( KOOKABURRA ): 0,
   _stop_key( INDO_CHEETAH ): 1,
   _stop_key( AUSTRALASIA_TIGER ): 2,
   _stop_key( WESTERN_GREY_KANGAROO ): 2,
   KANGAROO_WALK_THRU_STOP_KEY: 2,
   _stop_key( HIGHLAND_CATTLE ): 3,
   _stop_key( WEST_CAUCASIAN_TUR ): 4,
   _stop_key( AFRICAN_LION ): 5,
   _stop_key( AFRICA_PENGUIN ): 6,
   _stop_key( OSTRICH ): 7,
   _stop_key( ZEBRA ): 8,
   _stop_key( AFRICA_CHEETAH ): 9,
   _stop_key( OSTRICH_WHITE_RHINO_VIEWING ): 10,
   _stop_key( OSTRICH_KESHO_PARK_OFFSHOOT ): 11,
   _stop_key( MARABOU_WHITE_RHINO_VIEWING ): 12,
   _stop_key( WARTHOG ): 13,
   _stop_key( MASAI_GIRAFFE ): 14,
   _stop_key( MARABOU_PAVILION_SAVANNA_OVERLOOK ): 15,
   _stop_key( GREATER_KUDU_PAVILION_SAVANNA_OVERLOOK ): 16,
   _stop_key( SOUTHERN_GROUND_HORNBILL_PAVILION_SAVANNA_OVERLOOK ): 17,
   _stop_key( WHITE_HEADED_VULTURE_PAVILION_SAVANNA_OVERLOOK ): 18,
}

LOOP_INDEX_BY_STOP_KEY = {
   _stop_key( KOOKABURRA ): 0,
   _stop_key( INDO_CHEETAH ): 1,
   _stop_key( AUSTRALASIA_TIGER ): 0,
   _stop_key( WESTERN_GREY_KANGAROO ): 0,
   KANGAROO_WALK_THRU_STOP_KEY: 0,
   _stop_key( HIGHLAND_CATTLE ): 2,
   _stop_key( WEST_CAUCASIAN_TUR ): 2,
   _stop_key( AFRICAN_LION ): 3,
   _stop_key( AFRICA_PENGUIN ): 3,
   _stop_key( OSTRICH ): 3,
   _stop_key( ZEBRA ): 3,
   _stop_key( AFRICA_CHEETAH ): 3,
   _stop_key( OSTRICH_WHITE_RHINO_VIEWING ): 3,
   _stop_key( OSTRICH_KESHO_PARK_OFFSHOOT ): 3,
   _stop_key( MARABOU_WHITE_RHINO_VIEWING ): 3,
   _stop_key( WARTHOG ): 3,
   _stop_key( MASAI_GIRAFFE ): 4,
   _stop_key( MARABOU_PAVILION_SAVANNA_OVERLOOK ): 5,
   _stop_key( GREATER_KUDU_PAVILION_SAVANNA_OVERLOOK ): 5,
   _stop_key( SOUTHERN_GROUND_HORNBILL_PAVILION_SAVANNA_OVERLOOK ): 5,
   _stop_key( WHITE_HEADED_VULTURE_PAVILION_SAVANNA_OVERLOOK ): 5,
}

@pytest.fixture
def stub_loop_schedule_unit_builder_dependencies(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: WALK_NODE_IDS.get(
         ( species, exhibit, enclosure_name ) ) )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loops_by_id',
      lambda: LOOPS_BY_ID )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loop_id_by_stop_key',
      lambda: LOOP_ID_BY_STOP_KEY )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loop_side_cluster_id_by_loop_id',
      lambda: LOOP_SIDE_CLUSTER_ID_BY_LOOP_ID )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loop_index_in_side_cluster_by_loop_id',
      lambda: LOOP_INDEX_IN_SIDE_CLUSTER_BY_LOOP_ID )
   monkeypatch.setattr(
      MasterRouteProvider,
      'route_index_by_stop_key',
      lambda: ROUTE_INDEX_BY_STOP_KEY )
   monkeypatch.setattr(
      MasterRouteProvider,
      'loop_index_by_stop_key',
      lambda: LOOP_INDEX_BY_STOP_KEY )

def Test_Build_TestGroupedAnimals_ExpectLoopMetadataAndWalkEndpoints(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopAnimalGrouper.group( [ KOOKABURRA, INDO_CHEETAH ] ) )

   assert len( loop_units ) == 2

   australasia_unit = loop_units[ Position.FIRST ]
   indo_unit = loop_units[ Position.SECOND ]

   assert australasia_unit.loop_id == 'australasia'
   assert australasia_unit.side_cluster_id == 'north'
   assert australasia_unit.entry_walk_node_id == 'n-kookaburra'
   assert australasia_unit.exit_walk_node_id == 'n-kookaburra'
   assert [ animal.species for animal in australasia_unit.stops ] == [ 'Kookaburra' ]

   assert indo_unit.loop_id == 'indo_malaya'
   assert indo_unit.side_cluster_id == 'south'
   assert indo_unit.entry_walk_node_id == 'n-indo-cheetah'
   assert indo_unit.exit_walk_node_id == 'n-indo-cheetah'
   assert [ animal.species for animal in indo_unit.stops ] == [ TestPlaces.animals.CHEETAH ]


def Test_Build_TestPartialLoopAnimal_ExpectItineraryAnimalEndpoints(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopAnimalGrouper.group( [ AUSTRALASIA_TIGER ] ) )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'australasia'
   assert loop_units[ Position.FIRST ].entry_walk_node_id == 'n-tiger'
   assert loop_units[ Position.FIRST ].exit_walk_node_id == 'n-tiger'


def Test_Build_TestTwoWayLoop_ExpectTraversalAndEndpoints(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopAnimalGrouper.group( [ HIGHLAND_CATTLE, WEST_CAUCASIAN_TUR ] ) )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].traversal == TWO_WAY_LOOP_TRAVERSAL
   assert loop_units[ Position.FIRST ].entry_walk_node_id == 'n-highland'
   assert loop_units[ Position.FIRST ].exit_walk_node_id == 'n-tur'


def Test_Reversed_TestTwoWayLoop_ExpectSwappedEndpointsAndStops(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopAnimalGrouper.group( [ HIGHLAND_CATTLE, WEST_CAUCASIAN_TUR ] ) )
   reversed_unit = LoopScheduleUnitBuilder.reversed( loop_units[ Position.FIRST ] )

   assert reversed_unit.entry_walk_node_id == 'n-tur'
   assert reversed_unit.exit_walk_node_id == 'n-highland'
   assert [ animal.species for animal in reversed_unit.stops ] == [
      WEST_CAUCASIAN_TUR_2,
      HIGHLAND_CATTLE_2,
   ]


def Test_Orientations_TestTwoWayLoop_ExpectForwardAndReversed(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopAnimalGrouper.group( [ HIGHLAND_CATTLE, WEST_CAUCASIAN_TUR ] ) )
   orientations = LoopScheduleUnitBuilder.orientations( loop_units[ Position.FIRST ] )

   assert len( orientations ) == 2
   assert orientations[ Position.FIRST ].entry_walk_node_id == 'n-highland'
   assert orientations[ Position.FIRST ].exit_walk_node_id == 'n-tur'
   assert orientations[ Position.SECOND ].entry_walk_node_id == 'n-tur'
   assert orientations[ Position.SECOND ].exit_walk_node_id == 'n-highland'
   assert [ animal.species for animal in orientations[ Position.SECOND ].stops ] == [
      WEST_CAUCASIAN_TUR_2,
      HIGHLAND_CATTLE_2,
   ]


def Test_Build_TestLoopViewingSpotOrder_ExpectSortedStops(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      [
         [
            AFRICA_CHEETAH,
            AFRICA_PENGUIN,
         ],
      ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [ animal.species for animal in loop_units[ Position.FIRST ].stops ] == [
      AFRICAN_PENGUIN,
      TestPlaces.animals.CHEETAH,
   ]


def Test_Build_TestLionPenguinCheetah_ExpectSingleSavannaLoopUnit(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      [
         [
            AFRICAN_LION,
            AFRICA_PENGUIN,
            AFRICA_CHEETAH,
         ],
      ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [ animal.species for animal in loop_units[ Position.FIRST ].stops ] == [
      AFRICAN_LION_2,
      AFRICAN_PENGUIN,
      TestPlaces.animals.CHEETAH,
   ]


def Test_Build_TestWarthogBeforeGiraffe_ExpectSeparateSavannaAndGiraffeUnits(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopStopGrouper.group( [ WARTHOG, MASAI_GIRAFFE ] ) )

   assert len( loop_units ) == 2
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [ animal.species for animal in loop_units[ Position.FIRST ].stops ] == [ 'Warthog' ]
   assert loop_units[ Position.SECOND ].loop_id == 'african_rainforest_giraffe'
   assert [ animal.species for animal in loop_units[ Position.SECOND ].stops ] == [ MASAI_GIRAFFE_2 ]


def Test_Build_TestUnmappedAnimal_ExpectNoLoopMetadata(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build( [ [ UNKNOWN_ANIMAL ] ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id is None
   assert loop_units[ Position.FIRST ].side_cluster_id is None


def Test_Build_TestWovenAttractionBetweenAnimals_ExpectMasterRouteOrder(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   stops = [
      AUSTRALASIA_TIGER,
      KANGAROO_WALK_THRU,
      WESTERN_GREY_KANGAROO,
   ]
   loop_units = LoopScheduleUnitBuilder.build(
      MasterRouteLoopStopGrouper.group( stops ) )

   australasia = next(
      unit
      for unit in loop_units
      if unit.loop_id == 'australasia' )
   ordered_names = [
      stop.attraction
      if isinstance( stop, ItineraryAttractionRecord )
      else stop.species
      for stop in australasia.stops
   ]

   assert ordered_names == [
      WESTERN_GREY_KANGAROO_2,
      KANGAROO_WALK_THRU_2,
      AMUR_TIGER,
   ]


def Test_Build_TestPavilionSavannaOverlookStops_ExpectExcludedFromSavannaLoop(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      [
         [
            MARABOU_WHITE_RHINO_VIEWING,
            MARABOU_PAVILION_SAVANNA_OVERLOOK,
            GREATER_KUDU_PAVILION_SAVANNA_OVERLOOK,
            SOUTHERN_GROUND_HORNBILL_PAVILION_SAVANNA_OVERLOOK,
            WHITE_HEADED_VULTURE_PAVILION_SAVANNA_OVERLOOK,
         ],
      ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [
      ( animal.species, animal.enclosure_name )
      for animal in loop_units[ Position.FIRST ].stops
   ] == [
      ( MARABOU_STORK, WHITE_RHINO_VIEWING ),
   ]


def Test_Build_TestZebraSavannaGrasslands_ExpectExcludedFromSavannaLoop(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      [ [ ZEBRA_SAVANNA_GRASSLANDS, ZEBRA ] ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [ ( animal.species, animal.enclosure_name ) for animal in loop_units[ Position.FIRST ].stops ] == [
      ( GREVY_S_ZEBRA, None ),
   ]


def Test_Build_TestOstrichEnclosures_ExpectMasterRouteOrder(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   loop_units = LoopScheduleUnitBuilder.build(
      [
         [
            OSTRICH_KESHO_PARK_OFFSHOOT,
            OSTRICH_WHITE_RHINO_VIEWING,
            OSTRICH,
         ],
      ] )

   assert len( loop_units ) == 1
   assert loop_units[ Position.FIRST ].loop_id == 'africa_savanna_canadian_domain'
   assert [ animal.enclosure_name for animal in loop_units[ Position.FIRST ].stops ] == [
      None,
      WHITE_RHINO_VIEWING,
      KESHO_PARK_OFFSHOOT,
   ]


def Test_WalkNodeIdForStop_TestTransportation_ExpectResolvedNode(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      TransportationWalkNodeResolver,
      'resolve',
      lambda transportation_name: 'n-zoomobile' )

   result = LoopScheduleUnitBuilder.walk_node_id_for_stop(
      ItineraryTransportationRecord(
         transportation=TestPlaces.transportation.ZOOMMOBILE,
         added_as_attraction=True,
         old_likelihood=None,
         new_likelihood=100 ) )

   assert result == 'n-zoomobile'


def Test_WalkNodeIdForStop_TestKnownAttraction_ExpectWalkNodeId(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MapLocationWalkNodeLookup,
      'for_map_location',
      lambda kind, name: MapLocationWalkNode(
         kind=MapLocationKind.ATTRACTION,
         name=name,
         location='',
         x=0.0,
         y=0.0,
         walk_node_id='n-carousel',
         snap_distance_px=0.0 ) )

   result = LoopScheduleUnitBuilder.walk_node_id_for_stop(
      ItineraryAttractionRecord(
         attraction=TestPlaces.attractions.CONSERVATION_CAROUSEL,
         old_likelihood=None,
         new_likelihood=100 ) )

   assert result == 'n-carousel'


def Test_WalkEndpointNodeIdsForStops_TestEmptyStops_ExpectNoneEndpoints() -> None:
   result = LoopScheduleUnitBuilder._walk_endpoint_node_ids_for_stops( [] )

   assert result == ( None, None )


def Test_StopsInMasterRouteLoopOrder_TestNoMappedStops_ExpectOriginalOrder(
      stub_loop_schedule_unit_builder_dependencies: None ) -> None:
   stops = [ UNKNOWN_ANIMAL ]

   ordered = LoopScheduleUnitBuilder._stops_in_master_route_loop_order(
      LOOPS_BY_ID[ 'africa_savanna_canadian_domain' ],
      stops )

   assert ordered == stops


def Test_WalkNodeIdForStop_TestUnknownAttraction_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MapLocationWalkNodeLookup,
      'for_map_location',
      lambda kind, name: None )

   result = LoopScheduleUnitBuilder.walk_node_id_for_stop(
      ItineraryAttractionRecord(
         attraction='Not A Real Attraction',
         old_likelihood=None,
         new_likelihood=100 ) )

   assert result is None


def Test_Key_TestViewingSpot_ExpectNameKey() -> None:
   reference = ViewingSpotReference(
      species=AFRICAN_LION_2,
      exhibit=AFRICA_SAVANNA,
      name=TestPlaces.enclosures.OUTDOOR )

   result = reference.key()

   assert result == ViewingSpotNameKey(
      AFRICAN_LION_2,
      AFRICA_SAVANNA,
      TestPlaces.enclosures.OUTDOOR )
