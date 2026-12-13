from __future__ import annotations

from typing import NamedTuple

from ...data_access.itinerary_animal_record import ItineraryAnimalRecord


class TimedAnimalSpan( NamedTuple ):
   start_seconds: int
   end_seconds: int
   animal: ItineraryAnimalRecord
