from __future__ import annotations

from typing import NamedTuple


class DrinkingFountainAvailability( NamedTuple ):
   is_closed: bool
   closed_message: str | None
   likelihood: float
