from __future__ import annotations

from typing import NamedTuple

from ...models.itinerary_transportation_leg import ItineraryTransportationLeg
from ...types import Types


class TransportationSaveTiming( NamedTuple ):
   end_time: Types.ScheduleTimeKey
   legs: list[ ItineraryTransportationLeg ]
