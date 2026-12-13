from __future__ import annotations

from dataclasses import dataclass

from .walk_graph_neighbor import WalkGraphNeighbor


@dataclass( frozen=True )
class ShortestPath:
   node_ids: list[ str ]
   length_px: float


WalkGraphAdjacency = dict[ str, list[ WalkGraphNeighbor ] ]
