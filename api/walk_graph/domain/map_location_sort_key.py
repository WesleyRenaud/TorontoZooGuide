from __future__ import annotations

from typing import NamedTuple


class MapLocationSortKey( NamedTuple ):
   kind: str
   name: str
   location: str
   enclosure_name: str
