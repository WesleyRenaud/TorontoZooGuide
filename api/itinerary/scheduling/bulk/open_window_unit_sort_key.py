from __future__ import annotations

from typing import NamedTuple


class OpenWindowUnitSortKey( NamedTuple ):
   corridor_rank: float
   pin_rank: float
   distance_rank: float
   cluster_rank: float
   loop_id: str
