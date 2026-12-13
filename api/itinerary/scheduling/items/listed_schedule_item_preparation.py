from __future__ import annotations

from typing import NamedTuple

from ...results.itinerary_save_result import ItinerarySaveResult
from ....shared.enums import ItineraryErrorType


class ListedScheduleItemPreparation( NamedTuple ):
   suppressed_warnings: list[ ItineraryErrorType ]
   save_result: ItinerarySaveResult | None
