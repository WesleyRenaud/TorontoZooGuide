from __future__ import annotations

from typing import NamedTuple


class ShortestPathFrontierEntry( NamedTuple ):
   distance: float
   node_id: str
