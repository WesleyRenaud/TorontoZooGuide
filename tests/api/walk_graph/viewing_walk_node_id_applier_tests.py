from __future__ import annotations

import json
from unittest.mock import MagicMock

from api_test_support.test_places import TestPlaces
import pytest

from api.models.animal import Animal
from api.walk_graph.data_access.enclosure_viewing_walk_node_provider import EnclosureViewingWalkNodeProvider
from api.walk_graph.domain.enclosure_viewing_walk_node import EnclosureViewingWalkNode
from api.walk_graph.enclosure_viewing_walk_node_lookup import EnclosureViewingWalkNodeLookup
from api.walk_graph.viewing_walk_node_id_applier import ViewingWalkNodeIdApplier

ALDABRA_TORTOISE = 'Aldabra Tortoise'

AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION

TORTOISE_OUTDOOR: EnclosureViewingWalkNode = {
   'species': ALDABRA_TORTOISE,
   'exhibit': AFRICAN_RAINFOREST_PAVILION,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 47.091,
   'y': 66.261,
   'walk_node_id': 'v-9001',
   'snap_distance_px': 0.0,
}

WALK_NODE_ROWS = [ TORTOISE_OUTDOOR ]

ENCLOSURE_VIEWING_ROWS = [
   {
      'species': ALDABRA_TORTOISE,
      'exhibit': AFRICAN_RAINFOREST_PAVILION,
      'name': TestPlaces.enclosures.OUTDOOR,
      'enclosure_type': TestPlaces.enclosures.OUTDOOR,
      'x_coord': 47.091,
      'y_coord': 66.261,
   },
]

def _clear_lookup_cache() -> None:
   EnclosureViewingWalkNodeLookup.by_viewing_spot.cache_clear()
   EnclosureViewingWalkNodeLookup.walk_node_id_by_enclosure_name.cache_clear()

@pytest.fixture
def stub_enclosure_viewing_walk_nodes( monkeypatch: pytest.MonkeyPatch ) -> None:
   _clear_lookup_cache()
   monkeypatch.setattr(
      EnclosureViewingWalkNodeProvider,
      'fetch_records',
      lambda: WALK_NODE_ROWS )
   stub_path = MagicMock()
   stub_path.read_text.return_value = json.dumps( ENCLOSURE_VIEWING_ROWS )
   monkeypatch.setattr(
      'api.walk_graph.enclosure_viewing_walk_node_lookup.Paths.ENCLOSURE_VIEWING_PATH',
      stub_path )
   yield
   _clear_lookup_cache()

def Test_Apply_TestOutdoorAldabraTortoise_ExpectViewingWalkNodeId(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   animal = Animal(
      species=ALDABRA_TORTOISE,
      exhibit=AFRICAN_RAINFOREST_PAVILION,
      enclosure_name=TestPlaces.enclosures.OUTDOOR,
      x_coord=47.091,
      y_coord=66.261 )

   ViewingWalkNodeIdApplier.apply( animal )

   assert animal.viewing_walk_node_id == 'v-9001'
