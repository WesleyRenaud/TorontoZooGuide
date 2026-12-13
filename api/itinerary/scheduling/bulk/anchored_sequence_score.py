from __future__ import annotations

from typing import NamedTuple


class AnchoredSequenceScore( NamedTuple ):
   event_travel_distance: float
   dead_time_seconds: float
   loop_id: str
