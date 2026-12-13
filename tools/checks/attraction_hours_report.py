from __future__ import annotations

from typing import NamedTuple


class AttractionHoursReport( NamedTuple ):
   lines: list[ str ]
   clock: str | None
