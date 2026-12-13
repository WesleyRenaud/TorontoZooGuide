from __future__ import annotations

from dataclasses import dataclass

from tools.lint.import_sort_key import ImportSortKey


@dataclass( frozen=True )
class ImportDeclaration:
   group: str
   sort_key: ImportSortKey
   text: str
