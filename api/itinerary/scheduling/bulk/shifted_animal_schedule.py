from __future__ import annotations

from typing import NamedTuple

from ...data_access.itinerary_animal_record import ItineraryAnimalRecord
from ....types import Types


class ShiftedAnimalSchedule( NamedTuple ):
   animal: ItineraryAnimalRecord
   start_time: Types.ScheduleTimeKey
   end_time: Types.ScheduleTimeKey
