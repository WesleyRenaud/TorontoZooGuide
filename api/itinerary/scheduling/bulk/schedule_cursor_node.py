from __future__ import annotations

from typing import NamedTuple


class ScheduleCursorNode( NamedTuple ):
   cursor_seconds: int
   walk_node_id: str
