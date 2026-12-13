from __future__ import annotations

from typing import NamedTuple

from .loop_schedule_stop import LoopScheduleStop


class LoopScheduleResult( NamedTuple ):
   stops: list[ LoopScheduleStop.Stop ]
   cursor_seconds: int
