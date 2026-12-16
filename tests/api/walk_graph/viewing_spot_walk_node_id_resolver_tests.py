from __future__ import annotations

import json
from unittest.mock import MagicMock

from api_test_support.test_places import TestPlaces
import pytest

from api.walk_graph.data_access.enclosure_viewing_walk_node_provider import EnclosureViewingWalkNodeProvider
from api.walk_graph.domain.enclosure_viewing_walk_node import EnclosureViewingWalkNode
from api.walk_graph.enclosure_viewing_walk_node_lookup import EnclosureViewingWalkNodeLookup
from api.walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver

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


def Test_Resolve_TestOutdoorEnclosureName_ExpectWalkNodeId(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   result = ViewingSpotWalkNodeIdResolver.resolve(
      ALDABRA_TORTOISE,
      AFRICAN_RAINFOREST_PAVILION,
      TestPlaces.enclosures.OUTDOOR )

   assert result == 'v-9001'


def Test_Resolve_TestCoordinates_ExpectWalkNodeId(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   result = ViewingSpotWalkNodeIdResolver.resolve(
      ALDABRA_TORTOISE,
      AFRICAN_RAINFOREST_PAVILION,
      None,
      47.091,
      66.261 )

   assert result == 'v-9001'


def Test_ResolveForCoordinates_TestMissingCoordinate_ExpectNone() -> None:
   result = ViewingSpotWalkNodeIdResolver.resolve_for_coordinates(
      ALDABRA_TORTOISE,
      AFRICAN_RAINFOREST_PAVILION,
      47.091,
      None )

   assert result is None


def Test_ResolveForCoordinates_TestUnknownSpot_ExpectNone(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   result = ViewingSpotWalkNodeIdResolver.resolve_for_coordinates(
      'Unknown Species',
      'Nowhere',
      0.0,
      0.0 )

   assert result is None
