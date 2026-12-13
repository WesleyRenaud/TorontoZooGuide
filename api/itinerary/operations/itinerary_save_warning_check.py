from __future__ import annotations

from typing import NamedTuple

from .itinerary_save_context import ItinerarySaveContext
from ..results.itinerary_save_result import ItinerarySaveResult


class ItinerarySaveWarningCheck( NamedTuple ):
   context: ItinerarySaveContext
   save_result: ItinerarySaveResult | None
