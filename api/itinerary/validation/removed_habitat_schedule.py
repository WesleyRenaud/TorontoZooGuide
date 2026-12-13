from __future__ import annotations

from typing import NamedTuple

from ..data_access.itinerary_animal_save_carryover import ItineraryAnimalSaveCarryover
from ...types import Types


class RemovedHabitatSchedule( NamedTuple ):
   carryover: ItineraryAnimalSaveCarryover
   start_time: Types.ScheduleTimeKey
   end_time: Types.ScheduleTimeKey
