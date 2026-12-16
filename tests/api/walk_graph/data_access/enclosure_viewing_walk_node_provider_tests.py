from __future__ import annotations

import json
from pathlib import Path

from api_test_support.test_places import TestPlaces

from api.walk_graph.data_access.enclosure_viewing_walk_node_provider import EnclosureViewingWalkNodeProvider
from api.walk_graph.domain.enclosure_viewing_walk_node import EnclosureViewingWalkNode

AFRICA_SAVANNA = TestPlaces.exhibits.AFRICA_SAVANNA

PROVIDER_RECORDS: list[ EnclosureViewingWalkNode ] = [
   {
      'species': 'Antelope',
      'exhibit': AFRICA_SAVANNA,
      'enclosure_type': TestPlaces.enclosures.OUTDOOR,
      'x': 30.0,
      'y': 40.0,
      'walk_node_id': 'n-2001',
      'snap_distance_px': 0.0,
   },
   {
      'species': 'Zebra',
      'exhibit': AFRICA_SAVANNA,
      'enclosure_type': TestPlaces.enclosures.OUTDOOR,
      'x': 31.0,
      'y': 41.0,
      'walk_node_id': 'n-2002',
      'snap_distance_px': 1.5,
   },
]


def Test_FetchRecords_TestJsonFile_ExpectParsedRecords( tmp_path: Path ) -> None:
   records_path = tmp_path / 'enclosure_viewing_walk_node.json'
   records_path.write_text( json.dumps( PROVIDER_RECORDS ), encoding='utf-8' )

   records = EnclosureViewingWalkNodeProvider.fetch_records( path=records_path )

   assert records == PROVIDER_RECORDS
