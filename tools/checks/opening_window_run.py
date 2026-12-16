from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from api.shared.peak_months import PeakMonths
from .check_report import CheckReport
from .opening_window import OpeningWindow
from .weekday_window import WeekdayWindow


TCard = TypeVar( 'TCard' )
TPlace = TypeVar( 'TPlace' )
TSchedule = TypeVar( 'TSchedule' )


class OpeningWindowRun():
   @staticmethod
   def report_lines(
         database: Path,
         name: str,
         status: str | None,
         schedules: list[ TSchedule ],
         today: date,
         months: PeakMonths,
         kind: str,
         app_line: Callable[ [ str ], str ],
         fix: Callable[ [ Path, str, OpeningWindow ], str ] ) -> list[ str ]:
      pattern = WeekdayWindow.parse( status )

      if pattern == None:
         return []

      replacement = OpeningWindow.replacement(
         pattern,
         OpeningWindow.covering( schedules, name, today, kind ),
         today,
         months,
      )

      if replacement == None:
         return []

      return [
         CheckReport.join_lines( [
            app_line( name ),
            fix( database, name, replacement ),
         ] ),
      ]


   @staticmethod
   def check(
         database: Path,
         today: date,
         load: Callable[ [ Path ], list[ TPlace ] ],
         fetch: Callable[ [], list[ TCard ] ],
         listed: Callable[ [ TCard, list[ TPlace ] ], list[ str ] ],
         schedules: Callable[ [ Path ], list[ TSchedule ] ],
         months: Callable[ [ Path ], dict[ str, PeakMonths ] ],
         status: Callable[ [ TCard ], str | None ],
         kind: str,
         app_line: Callable[ [ str ], str ],
         fix: Callable[ [ Path, str, OpeningWindow ], str ],
         report: str ) -> int:
      places = load( database )
      stored = schedules( database )
      peak_months = months( database )
      seen: set[ str ] = set()
      lines: list[ str ] = []

      for card in fetch():
         for name in listed( card, places ):
            if name in seen:
               continue

            seen.add( name )
            lines.extend( OpeningWindowRun.report_lines(
               database,
               name,
               status( card ),
               stored,
               today,
               peak_months.get( name, PeakMonths() ),
               kind,
               app_line,
               fix,
            ) )

      found = sorted( lines, key=str.casefold )
      CheckReport.report_category(
         report,
         today,
         OpeningWindow.compared_note( today ),
         'checks.windowsDoNotAlign',
         found,
      )
      return sum( OpeningWindow.unfixed( line ) for line in found )
