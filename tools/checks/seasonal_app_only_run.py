from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from .check_report import CheckReport


TListing = TypeVar( 'TListing' )
TPlace = TypeVar( 'TPlace' )


class SeasonalAppOnlyRun():
   @staticmethod
   def check(
         database: Path,
         today: date,
         load: Callable[ [ Path ], list[ TPlace ] ],
         fetch: Callable[ [ date ], list[ TListing ] ],
         app_only: Callable[ [ list[ TListing ], list[ TPlace ], date ], list[ str ] ],
         fix: Callable[ [ Path, list[ str ] ], list[ str ] ],
         report: str ) -> int:
      places = load( database )
      listings = fetch( today )
      lines = fix( database, app_only( listings, places, today ) )

      print( CheckReport.heading( report, today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonAppOnly', lines )
      corrected = CheckReport.text( 'checks.setOpenForSeason' )
      return sum( corrected not in line for line in lines )
