from __future__ import annotations

from typing import NamedTuple


class TransportationLegKey( NamedTuple ):
   transportation: str
   from_station: str
   to_station: str
