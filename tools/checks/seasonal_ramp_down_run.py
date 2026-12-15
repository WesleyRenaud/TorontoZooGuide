from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from .check_report import CheckReport
from .constants import Constants


TListing = TypeVar( 'TListing' )
TPlace = TypeVar( 'TPlace' )


class SeasonalRampDownRun():
   @staticmethod
   def check(
         database: Path,
         today: date,
         load: Callable[ [ Path ], list[ TPlace ] ],
         fetch: Callable[ [ date ], list[ TListing ] ],
         missed: Callable[ [ list[ TListing ], list[ TPlace ], date ], list[ str ] ],
         unmatched_listings: Callable[ [ list[ TListing ], list[ TPlace ] ], list[ str ] ],
         fix: Callable[ [ Path, date, list[ str ] ], list[ str ] ],
         report: str ) -> int:
      if today.month not in Constants.WEBSITE_NOT_IN_APP_SEASON_MONTHS:
         return 0

      places = load( database )
      listings = fetch( today )
      lines = (
         fix( database, today, missed( listings, places, today ) )
         + unmatched_listings( listings, places )
      )

      print( CheckReport.heading( report, today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonWebsiteOnly', lines )
      corrected = CheckReport.text( 'checks.setClosedForSeasonFrom' )
      return sum( corrected not in line for line in lines )
