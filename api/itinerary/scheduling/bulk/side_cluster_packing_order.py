from __future__ import annotations

from typing import NamedTuple

from ....walk_graph.domain.loop_side_cluster_id import LoopSideClusterId


class SideClusterPackingOrder( NamedTuple ):
   cluster_ids: list[ LoopSideClusterId ] | None
   soft_pin_loop_ids: list[ str ] | None
