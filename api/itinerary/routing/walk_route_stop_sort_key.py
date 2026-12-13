from __future__ import annotations

from typing import NamedTuple


class WalkRouteStopSortKey( NamedTuple ):
   start_seconds: int
   schedule_item_kind: str
   item_key: str
