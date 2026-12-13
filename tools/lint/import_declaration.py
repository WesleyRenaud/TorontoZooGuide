from __future__ import annotations

from dataclasses import dataclass


@dataclass( frozen=True )
class ImportDeclaration:
   group: str
   sort_key: tuple[ str, str ]
   text: str
