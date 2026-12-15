from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_closure_run import SeasonalClosureRun
from .seasonal_restaurant_in_app_not_on_website_checker import SeasonalRestaurantInAppNotOnWebsiteChecker
from .seasonal_restaurant_ramp_down_on_website_not_in_app_checker import SeasonalRestaurantRampDownOnWebsiteNotInAppChecker
from .seasonal_restaurant_ramp_up_on_website_not_in_app_checker import SeasonalRestaurantRampUpOnWebsiteNotInAppChecker


class SeasonalRestaurantClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalRestaurant.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return SeasonalClosureRun.check(
         database,
         today,
         SeasonalRestaurantRampDownOnWebsiteNotInAppChecker.check_schedules,
         SeasonalRestaurantRampUpOnWebsiteNotInAppChecker.check_schedules,
         SeasonalRestaurantInAppNotOnWebsiteChecker.check_schedules,
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalRestaurantClosureChecker.main() )
