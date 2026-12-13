from __future__ import annotations

from typing import NamedTuple


class PreparedUnitSortKey( NamedTuple ):
   primary_rank: float
   secondary_rank: float
   loop_id: str
