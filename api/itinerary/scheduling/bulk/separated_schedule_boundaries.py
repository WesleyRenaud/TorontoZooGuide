from __future__ import annotations

from typing import NamedTuple

from ...routing.itinerary_stop import ItineraryStop
from ...routing.loop_schedule_pin import LoopSchedulePin


class SeparatedScheduleBoundaries( NamedTuple ):
   fixed_time_stops: list[ ItineraryStop ]
   loop_pins: list[ LoopSchedulePin ]
