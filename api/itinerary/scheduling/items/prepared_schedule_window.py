from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from ..core.time_block import TimeBlock
from ...data_access.saved_itinerary import SavedItinerary
from ....shared.operating_hours import OperatingHours


@dataclass( frozen=True )
class PreparedScheduleWindow:
   saved_itinerary: SavedItinerary
   window: TimeBlock
   visit_date: date
   zoo_operating_hours: OperatingHours | None = None
