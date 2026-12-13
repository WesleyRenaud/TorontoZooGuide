from __future__ import annotations

from typing import NamedTuple


class WaitFillerPackBounds( NamedTuple ):
   free_pack_end_seconds: int
   planned_active_start_seconds: int
