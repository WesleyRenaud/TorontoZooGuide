from __future__ import annotations

from typing import NamedTuple

from .closure_update import ClosureUpdate


class ClosureRealignment( NamedTuple ):
   extended: list[ ClosureUpdate ]
   trimmed: list[ ClosureUpdate ]
