from __future__ import annotations

from typing import NamedTuple


class AttractionDayLikelihood( NamedTuple ):
   likelihood: int
   closed_message: str | None
   is_closed_for_season: bool
