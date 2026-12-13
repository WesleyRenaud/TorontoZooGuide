from __future__ import annotations

from typing import NamedTuple


class NonPinnedPackResult( NamedTuple ):
   cursor_seconds: int
   should_abort: bool
