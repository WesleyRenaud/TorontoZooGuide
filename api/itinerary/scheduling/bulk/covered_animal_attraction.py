from __future__ import annotations

from typing import NamedTuple

from ...data_access.itinerary_animal_record import ItineraryAnimalRecord


class CoveredAnimalAttraction( NamedTuple ):
   animal_row: ItineraryAnimalRecord
   attraction_name: str
