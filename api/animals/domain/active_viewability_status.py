from __future__ import annotations

from typing import NamedTuple


class ActiveViewabilityStatus( NamedTuple ):
   is_active: bool
   message: str | None
