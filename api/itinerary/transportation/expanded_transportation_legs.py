from __future__ import annotations

from typing import NamedTuple

from ...models.itinerary_transportation_leg import ItineraryTransportationLeg
from ...types import Types


class ExpandedTransportationLegs( NamedTuple ):
   legs: list[ ItineraryTransportationLeg ]
   end_time: Types.ScheduleTimeKey
