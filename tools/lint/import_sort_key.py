from __future__ import annotations

from typing import NamedTuple


class ImportSortKey( NamedTuple ):
   module: str
   alias: str
