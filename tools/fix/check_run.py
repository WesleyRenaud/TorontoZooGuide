from __future__ import annotations

from typing import NamedTuple


class CheckRun( NamedTuple ):
   body: str
   exit_code: int
