from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from .check_report import CheckReport


TChange = TypeVar( 'TChange' )
TPlan = TypeVar( 'TPlan' )


class ClosureNoticeRun():
   @staticmethod
   def lines(
         changes: list[ TChange ],
         label: Callable[ [ TChange ], str ],
         line: Callable[ [ TChange ], str ] ) -> list[ str ]:
      ordered = sorted( changes, key=lambda change: label( change ).casefold() )
      return [ line( change ) for change in ordered ]


   @staticmethod
   def check(
         database: Path,
         today: date,
         plan: Callable[ [ Path, date ], TPlan ],
         fix: Callable[ [ Path, TPlan ], None ],
         added: Callable[ [ TPlan ], list[ str ] ],
         ended: Callable[ [ TPlan ], list[ str ] ],
         windows: Callable[ [ TPlan ], list[ str ] ],
         phrases: list[ str ],
         report: str ) -> int:
      built = plan( database, today )
      fix( database, built )
      added_lines = added( built )
      ended_lines = ended( built )
      window_lines = windows( built )

      print( CheckReport.heading( report, today ) )
      print()
      CheckReport.print_category( 'checks.websiteOnly', added_lines )
      CheckReport.print_category( 'checks.appOnly', ended_lines )
      CheckReport.print_category( 'checks.windowsDoNotAlign', window_lines )
      corrected = [ CheckReport.text( phrase ) for phrase in phrases ]
      lines = added_lines + ended_lines + window_lines
      return sum(
         all( phrase not in line for phrase in corrected )
         for line in lines
      )
