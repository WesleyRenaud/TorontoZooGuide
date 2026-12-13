from __future__ import annotations

from typing import NamedTuple


class SourceEdit( NamedTuple ):
   start: int
   end: int
   text: str
