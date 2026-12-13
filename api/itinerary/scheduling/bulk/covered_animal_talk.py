from __future__ import annotations

from typing import NamedTuple

from ...data_access.itinerary_animal_record import ItineraryAnimalRecord
from ...routing.loop_schedule_pin import LoopSchedulePin


class CoveredAnimalTalk( NamedTuple ):
   animal_row: ItineraryAnimalRecord
   loop_pin: LoopSchedulePin
