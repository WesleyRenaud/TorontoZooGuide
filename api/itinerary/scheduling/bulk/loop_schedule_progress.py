from __future__ import annotations

from typing import NamedTuple

from .loop_schedule_stop import LoopScheduleStop


class LoopScheduleProgress( NamedTuple ):
   cursor_seconds: int
   stops: list[ LoopScheduleStop.Stop ]
