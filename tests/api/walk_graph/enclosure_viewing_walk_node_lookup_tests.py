from __future__ import annotations

import json
from unittest.mock import MagicMock

from api_test_support.test_places import TestPlaces
import pytest

from api.walk_graph.data_access.enclosure_viewing_walk_node_provider import EnclosureViewingWalkNodeProvider
from api.walk_graph.domain.enclosure_viewing_walk_node import EnclosureViewingWalkNode
from api.walk_graph.enclosure_viewing_walk_node_lookup import EnclosureViewingWalkNodeLookup

GREATER_KUDU = 'Greater Kudu'
GREVY_S_ZEBRA = TestPlaces.animals.GREVYS_ZEBRA
MISSING_WALK_NODE = 'Missing Walk Node'
SAVANNA_OVERLOOK = 'Savanna Overlook'
WESTERN_LOWLAND_GORILLA = TestPlaces.animals.WESTERN_LOWLAND_GORILLA

AFRICAN_RAINFOREST_PAVILION = TestPlaces.exhibits.AFRICAN_RAINFOREST_PAVILION
AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA
CANADIAN_DOMAIN = TestPlaces.exhibits.CANADIAN_DOMAIN

GORILLA_INDOOR: EnclosureViewingWalkNode = {
   'species': WESTERN_LOWLAND_GORILLA,
   'exhibit': AFRICAN_RAINFOREST_PAVILION,
   'enclosure_type': TestPlaces.enclosures.INDOOR,
   'x': 10.0,
   'y': 20.0,
   'walk_node_id': 'v-1001',
   'snap_distance_px': 0.0,
}

GORILLA_OUTDOOR: EnclosureViewingWalkNode = {
   'species': WESTERN_LOWLAND_GORILLA,
   'exhibit': AFRICAN_RAINFOREST_PAVILION,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 11.0,
   'y': 21.0,
   'walk_node_id': 'v-1002',
   'snap_distance_px': 0.0,
}

KUDU_SAVANNA_OUTDOOR_A: EnclosureViewingWalkNode = {
   'species': GREATER_KUDU,
   'exhibit': AFRICA_SAVANNA,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 30.0,
   'y': 40.0,
   'walk_node_id': 'v-2001',
   'snap_distance_px': 0.0,
}

KUDU_SAVANNA_OUTDOOR_B: EnclosureViewingWalkNode = {
   'species': GREATER_KUDU,
   'exhibit': AFRICA_SAVANNA,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 31.0,
   'y': 41.0,
   'walk_node_id': 'v-2002',
   'snap_distance_px': 0.0,
}

KUDU_PAVILION_OUTDOOR: EnclosureViewingWalkNode = {
   'species': GREATER_KUDU,
   'exhibit': AFRICAN_RAINFOREST_PAVILION,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 12.0,
   'y': 22.0,
   'walk_node_id': 'v-2003',
   'snap_distance_px': 0.0,
}

ZEBRA_SAVANNA: EnclosureViewingWalkNode = {
   'species': GREVY_S_ZEBRA,
   'exhibit': AFRICA_SAVANNA,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 50.0,
   'y': 60.0,
   'walk_node_id': 'v-3001',
   'snap_distance_px': 0.0,
}

ZEBRA_DOMAIN: EnclosureViewingWalkNode = {
   'species': GREVY_S_ZEBRA,
   'exhibit': CANADIAN_DOMAIN,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 51.0,
   'y': 61.0,
   'walk_node_id': 'v-3002',
   'snap_distance_px': 0.0,
}

OSTRICH_SAVANNA: EnclosureViewingWalkNode = {
   'species': 'Ostrich',
   'exhibit': AFRICA_SAVANNA,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 70.0,
   'y': 80.0,
   'walk_node_id': 'v-4001',
   'snap_distance_px': 0.0,
}

OSTRICH_PAVILION: EnclosureViewingWalkNode = {
   'species': 'Ostrich',
   'exhibit': AFRICAN_RAINFOREST_PAVILION,
   'enclosure_type': TestPlaces.enclosures.OUTDOOR,
   'x': 13.0,
   'y': 23.0,
   'walk_node_id': 'v-4002',
   'snap_distance_px': 0.0,
}

WALK_NODE_ROWS = [
   GORILLA_INDOOR,
   GORILLA_OUTDOOR,
   KUDU_SAVANNA_OUTDOOR_A,
   KUDU_SAVANNA_OUTDOOR_B,
   KUDU_PAVILION_OUTDOOR,
   ZEBRA_SAVANNA,
   ZEBRA_DOMAIN,
   OSTRICH_SAVANNA,
   OSTRICH_PAVILION,
]

ENCLOSURE_VIEWING_ROWS = [
   {
      'species': 'Ostrich',
      'exhibit': AFRICA_SAVANNA,
      'enclosure_type': TestPlaces.enclosures.OUTDOOR,
      'x_coord': 70.0,
      'y_coord': 80.0,
   },
   {
      'species': 'Ostrich',
      'exhibit': AFRICAN_RAINFOREST_PAVILION,
      'enclosure_type': TestPlaces.enclosures.OUTDOOR,
      'x_coord': 13.0,
      'y_coord': 23.0,
      'name': SAVANNA_OVERLOOK,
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


def Test_ForViewingSpot_TestCoordinates_ExpectMatchingRow(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   viewing_spot = EnclosureViewingWalkNodeLookup.for_viewing_spot(
      WESTERN_LOWLAND_GORILLA,
      AFRICAN_RAINFOREST_PAVILION,
      10.0,
      20.0 )

   assert viewing_spot == GORILLA_INDOOR


def Test_WalkNodeIdByEnclosureName_TestOstrichSpots_ExpectResolvedWalkNodes(
      stub_enclosure_viewing_walk_nodes: None ) -> None:
   walk_node_ids = EnclosureViewingWalkNodeLookup.walk_node_id_by_enclosure_name()

   assert walk_node_ids[
      ( 'Ostrich', AFRICA_SAVANNA, None )
   ] == 'v-4001'
   assert walk_node_ids[
      ( 'Ostrich', AFRICAN_RAINFOREST_PAVILION, SAVANNA_OVERLOOK )
   ] == 'v-4002'


def Test_WalkNodeIdByEnclosureName_TestMissingWalkNodeMatch_ExpectSkipped(
      stub_enclosure_viewing_walk_nodes: None,
      monkeypatch: pytest.MonkeyPatch ) -> None:
   _clear_lookup_cache()
   stub_path = MagicMock()
   stub_path.read_text.return_value = json.dumps( [
      *ENCLOSURE_VIEWING_ROWS,
      {
         'species': MISSING_WALK_NODE,
         'exhibit': 'Nowhere',
         'name': None,
         'enclosure_type': TestPlaces.enclosures.OUTDOOR,
         'x_coord': 99.0,
         'y_coord': 99.0,
      },
   ] )
   monkeypatch.setattr(
      'api.walk_graph.enclosure_viewing_walk_node_lookup.Paths.ENCLOSURE_VIEWING_PATH',
      stub_path )

   walk_node_ids = EnclosureViewingWalkNodeLookup.walk_node_id_by_enclosure_name()

   assert ( MISSING_WALK_NODE, 'Nowhere', None ) not in walk_node_ids
   _clear_lookup_cache()
