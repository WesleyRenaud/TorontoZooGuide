from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .constants import Constants
from .seasonal_attraction_comparison import SeasonalAttractionComparison
from tools.fix.seasonal_attraction_closed_until_month_fixer import SeasonalAttractionClosedUntilMonthFixer


class SeasonalAttractionRampDownOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalAttraction.description' )
      )


   @classmethod
   def category_lines( cls, database: Path, today: date ) -> list[ str ] | None:
      if today.month not in Constants.WEBSITE_NOT_IN_APP_SEASON_MONTHS:
         return None

      attractions = SeasonalAttractionComparison.load_seasonal_attractions( database )
      listings = SeasonalAttractionComparison.fetch_closed_for_season_attractions( today )
      matched = SeasonalAttractionComparison.missed_website_attractions(
         listings,
         attractions,
         today,
      )
      unmatched = SeasonalAttractionComparison.missed_unmatched_listings( listings, attractions )
      return SeasonalAttractionClosedUntilMonthFixer.fix( database, today, matched ) + unmatched


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      lines = cls.category_lines( database, today )

      if lines == None:
         return 0

      print( CheckReport.heading( 'seasonalAttraction', today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonWebsiteOnly', lines )
      corrected = CheckReport.text( 'checks.setClosedForSeasonFrom' )
      return sum( corrected not in line for line in lines )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalAttractionRampDownOnWebsiteNotInAppChecker.main() )
