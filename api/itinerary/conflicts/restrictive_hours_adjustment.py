from __future__ import annotations

from typing import NamedTuple

from ..data_access.itinerary_save_input import ItinerarySaveInput
from ..domain.itinerary_adjustment import ItineraryAdjustment


class RestrictiveHoursAdjustment( NamedTuple ):
   save_input: ItinerarySaveInput
   adjustments: list[ ItineraryAdjustment ]
