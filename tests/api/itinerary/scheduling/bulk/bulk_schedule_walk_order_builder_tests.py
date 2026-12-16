from __future__ import annotations

from api_test_support.test_places import TestPlaces
import pytest

from api.itinerary.data_access.itinerary_animal_record import ItineraryAnimalRecord
from api.itinerary.scheduling.bulk.bulk_schedule_walk_order_builder import BulkScheduleWalkOrderBuilder
from api.walk_graph.domain.animal_master_route_stop_key import AnimalMasterRouteStopKey
from api.walk_graph.domain.walk_graph import WalkGraph
from api.walk_graph.domain.walk_graph_node import WalkGraphNode
from api.walk_graph.master_route_provider import MasterRouteProvider
from api.walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
INDO_MALAYA_OUTDOOR = TestPlaces.exhibits.INDO_MALAYA_OUTDOOR
MARABOU_STORK = TestPlaces.animals.MARABOU_STORK
SAVANNA_OVERLOOK = 'Savanna Overlook'

PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION

ENTRANCE_NODE_ID = 'n-1'
CHEETAH_NODE_ID = 'n-cheetah'
FAR_NODE_ID = 'n-far'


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


MARABOU_SAVANNA = _animal_record(
   species=MARABOU_STORK,
   exhibit=AFRICA_SAVANNA,
   enclosure_name="Grevy's Zebra Enclosure",
)
HORNBILL_PAVILION = _animal_record(
   species='Southern Ground Hornbill',
   exhibit=PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
MARABOU_PAVILION = _animal_record(
   species=MARABOU_STORK,
   exhibit=PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
VULTURE_PAVILION = _animal_record(
   species='White-Headed Vulture',
   exhibit=PAVILION,
   enclosure_name=SAVANNA_OVERLOOK,
)
LION = _animal_record(
   species=TestPlaces.animals.AFRICAN_LION,
   exhibit=AFRICA_SAVANNA,
)
CHEETAH = _animal_record(
   species=TestPlaces.animals.CHEETAH,
   exhibit=INDO_MALAYA_OUTDOOR,
)
PENGUIN = _animal_record(
   species=TestPlaces.animals.AFRICAN_PENGUIN,
   exhibit=AFRICA_SAVANNA,
   enclosure_name=TestPlaces.enclosures.OUTDOOR,
)


def _node( node_id: str, x_px: float, y_px: float ) -> WalkGraphNode:
   return {
      'id': node_id,
      'x': x_px / 100.0,
      'y': y_px / 100.0,
      'x_px': x_px,
      'y_px': y_px,
   }


TEST_GRAPH: WalkGraph = {
   'map_width_px': 100,
   'map_height_px': 100,
   'entrance_node_id': ENTRANCE_NODE_ID,
   'nodes': [
      _node( ENTRANCE_NODE_ID, 0.0, 0.0 ),
      _node( CHEETAH_NODE_ID, 10.0, 0.0 ),
      _node( FAR_NODE_ID, 100.0, 0.0 ),
   ],
   'edges': [
      { 'from': ENTRANCE_NODE_ID, 'to': CHEETAH_NODE_ID, 'length_px': 10.0 },
      { 'from': ENTRANCE_NODE_ID, 'to': FAR_NODE_ID, 'length_px': 100.0 },
   ],
}

ROUTE_INDEX_BY_STOP_KEY = {
   _stop_key( MARABOU_SAVANNA ): 0,
   _stop_key( MARABOU_PAVILION ): 1,
   _stop_key( HORNBILL_PAVILION ): 2,
   _stop_key( VULTURE_PAVILION ): 3,
   _stop_key( PENGUIN ): 4,
   _stop_key( LION ): 5,
   _stop_key( CHEETAH ): 6,
}


@pytest.fixture
def stub_bulk_schedule_walk_order_dependencies(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      MasterRouteProvider,
      'route_index_by_stop_key',
      lambda: ROUTE_INDEX_BY_STOP_KEY )
   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: (
         CHEETAH_NODE_ID
         if species == TestPlaces.animals.CHEETAH and exhibit == INDO_MALAYA_OUTDOOR
         else None ) )


def Test_RepresentativeWalkNodeId_TestClosestViewingSpot_ExpectNearestNode(
      stub_bulk_schedule_walk_order_dependencies: None ) -> None:
   result = BulkScheduleWalkOrderBuilder.representative_walk_node_id(
      TEST_GRAPH,
      ENTRANCE_NODE_ID,
      TestPlaces.animals.CHEETAH,
      INDO_MALAYA_OUTDOOR )

   assert result == CHEETAH_NODE_ID


def Test_RepresentativeWalkNodeId_TestUnknownViewingSpot_ExpectNone(
      monkeypatch: pytest.MonkeyPatch ) -> None:
   monkeypatch.setattr(
      ViewingSpotWalkNodeIdResolver,
      'resolve',
      lambda species, exhibit, enclosure_name=None: None )

   result = BulkScheduleWalkOrderBuilder.representative_walk_node_id(
      TEST_GRAPH,
      ENTRANCE_NODE_ID,
      'Unknown Animal',
      'Nowhere' )

   assert result is None
