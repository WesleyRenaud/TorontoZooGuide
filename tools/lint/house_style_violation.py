from __future__ import annotations

from typing import NamedTuple


class HouseStyleViolation( NamedTuple ):
   path: str
   line: int
   column: int
   message: str
