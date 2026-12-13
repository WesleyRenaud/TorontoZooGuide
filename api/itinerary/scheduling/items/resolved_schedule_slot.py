from __future__ import annotations

from typing import NamedTuple

from ...results.itinerary_save_result import ItinerarySaveResult
from ....shared.schedule_time_range import ScheduleTimeRange


class ResolvedScheduleSlot( NamedTuple ):
   time_range: ScheduleTimeRange | None
   save_result: ItinerarySaveResult | None
