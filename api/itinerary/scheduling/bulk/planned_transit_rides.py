from __future__ import annotations

from typing import NamedTuple

from .planned_transit_ride import PlannedTransitRide


class PlannedTransitRides( NamedTuple ):
   rides_before_animals: list[ PlannedTransitRide | None ]
   return_ride: PlannedTransitRide | None
