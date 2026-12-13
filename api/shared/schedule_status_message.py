from __future__ import annotations

from typing import NamedTuple

from .enums.schedule_status import ScheduleStatus


class ScheduleStatusMessage( NamedTuple ):
   status: ScheduleStatus
   message: str | None
