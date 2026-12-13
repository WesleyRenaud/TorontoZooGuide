from __future__ import annotations

from typing import NamedTuple


class ExcludedWhereClause( NamedTuple ):
   clause: str
   params: list[ str ]
