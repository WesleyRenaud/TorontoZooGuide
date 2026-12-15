from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .constants import Constants
from .seasonal_restaurant_comparison import SeasonalRestaurantComparison
from tools.fix.seasonal_restaurant_closed_week_fixer import SeasonalRestaurantClosedWeekFixer


class SeasonalRestaurantRampUpOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalRestaurant.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      if today.month in Constants.WEBSITE_NOT_IN_APP_SEASON_MONTHS:
         return 0

      restaurants = SeasonalRestaurantComparison.load_seasonal_restaurants( database )
      listings = SeasonalRestaurantComparison.fetch_closed_for_season_restaurants( today )
      lines = SeasonalRestaurantClosedWeekFixer.fix(
         database,
         today,
         SeasonalRestaurantComparison.week_extension_names( listings, restaurants, today ),
      )
      unmatched = SeasonalRestaurantComparison.missed_unmatched_listings( listings, restaurants )

      print( CheckReport.heading( 'seasonalRestaurant', today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonReturningSoon', lines )
      CheckReport.print_category( 'checks.closedForSeasonWebsiteOnly', unmatched )
      return len( unmatched )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalRestaurantRampUpOnWebsiteNotInAppChecker.main() )
