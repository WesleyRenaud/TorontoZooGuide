from __future__ import annotations

from typing import NamedTuple

from ..types import Types


class ScheduleTimeRange( NamedTuple ):
   start: Types.ScheduleTimeKey
   end: Types.ScheduleTimeKey
