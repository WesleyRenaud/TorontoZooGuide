from __future__ import annotations

from typing import NamedTuple


class UpdateDisplaySortKey( NamedTuple ):
   type_order: int
   end_date: str
   title: str
