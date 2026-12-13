from __future__ import annotations

from ....walk_graph.domain.walk_graph import WalkGraph
from ....walk_graph.representative_walk_node_resolver import RepresentativeWalkNodeResolver
from ....walk_graph.viewing_spot_walk_node_id_resolver import ViewingSpotWalkNodeIdResolver


class BulkScheduleWalkOrderBuilder():
   @classmethod
   def representative_walk_node_id(
         cls,
         graph: WalkGraph,
         from_node_id: str,
         species: str,
         exhibit: str,
         enclosure_name: str | None = None ) -> str | None:
      return RepresentativeWalkNodeResolver.resolve(
         graph,
         from_node_id,
         cls._viewing_node_ids( species, exhibit, enclosure_name ) )


   @classmethod
   def _viewing_node_ids(
         cls,
         species: str,
         exhibit: str,
         enclosure_name: str | None ) -> list[ str ]:
      walk_node_id = ViewingSpotWalkNodeIdResolver.resolve(
         species,
         exhibit,
         enclosure_name )

      if walk_node_id is None:
         return []

      return [ walk_node_id ]
