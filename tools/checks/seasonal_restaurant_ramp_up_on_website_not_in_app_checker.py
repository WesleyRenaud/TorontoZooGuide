from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_ramp_up_run import SeasonalRampUpRun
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
      return SeasonalRampUpRun.check(
         database,
         today,
         SeasonalRestaurantComparison.load_seasonal_restaurants,
         SeasonalRestaurantComparison.fetch_closed_for_season_restaurants,
         SeasonalRestaurantComparison.week_extension_names,
         SeasonalRestaurantComparison.missed_unmatched_listings,
         SeasonalRestaurantClosedWeekFixer.fix,
         'seasonalRestaurant',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalRestaurantRampUpOnWebsiteNotInAppChecker.main() )
