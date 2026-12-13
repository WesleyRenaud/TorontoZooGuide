from __future__ import annotations

from typing import NamedTuple


class AmenityLikelihoodMessage( NamedTuple ):
   likelihood: int
   closed_message: str | None
