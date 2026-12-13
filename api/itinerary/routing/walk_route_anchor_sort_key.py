from __future__ import annotations

from typing import NamedTuple


class WalkRouteAnchorSortKey( NamedTuple ):
   start_seconds: int
   transit_endpoint_rank: int
   schedule_item_kind: str
   item_key: str
