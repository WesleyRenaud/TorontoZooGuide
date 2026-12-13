from __future__ import annotations

from typing import NamedTuple


class PreviousWalkStop( NamedTuple ):
   end_seconds: int
   walk_node_id: str
