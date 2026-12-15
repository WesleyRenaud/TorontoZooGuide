from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import TypeVar

from .check_report import CheckReport
from .constants import Constants


TListing = TypeVar( 'TListing' )
TPlace = TypeVar( 'TPlace' )


class SeasonalRampUpRun():
   @staticmethod
   def check(
         database: Path,
         today: date,
         load: Callable[ [ Path ], list[ TPlace ] ],
         fetch: Callable[ [ date ], list[ TListing ] ],
         extend: Callable[ [ list[ TListing ], list[ TPlace ], date ], list[ str ] ],
         unmatched_listings: Callable[ [ list[ TListing ], list[ TPlace ] ], list[ str ] ],
         fix: Callable[ [ Path, date, list[ str ] ], list[ str ] ],
         report: str ) -> int:
      if today.month in Constants.WEBSITE_NOT_IN_APP_SEASON_MONTHS:
         return 0

      places = load( database )
      listings = fetch( today )
      lines = fix( database, today, extend( listings, places, today ) )
      unmatched = unmatched_listings( listings, places )

      print( CheckReport.heading( report, today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonReturningSoon', lines )
      CheckReport.print_category( 'checks.closedForSeasonWebsiteOnly', unmatched )
      return len( unmatched )
