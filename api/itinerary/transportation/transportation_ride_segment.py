from __future__ import annotations

from typing import NamedTuple

from .transportation_route_leg_segment import TransportationRouteLegSegment
from ...types import Types


class TransportationRideSegment( NamedTuple ):
   start_time: Types.ScheduleTimeKey
   legs: list[ TransportationRouteLegSegment ]
