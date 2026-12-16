from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path

from .check_report import CheckReport


class CatalogueListRun():
   @staticmethod
   def check(
         database: Path,
         today: date,
         lines: Callable[ [ Path, date ], list[ str ] ],
         report: str,
         category: str ) -> int:
      found = lines( database, today )

      print( CheckReport.heading( report, today ) )
      print()
      CheckReport.print_category( category, found )
      return len( found )
