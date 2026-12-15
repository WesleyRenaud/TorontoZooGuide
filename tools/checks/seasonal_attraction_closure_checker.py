from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_attraction_in_app_not_on_website_checker import SeasonalAttractionInAppNotOnWebsiteChecker
from .seasonal_attraction_ramp_down_on_website_not_in_app_checker import SeasonalAttractionRampDownOnWebsiteNotInAppChecker
from .seasonal_attraction_ramp_up_on_website_not_in_app_checker import SeasonalAttractionRampUpOnWebsiteNotInAppChecker
from .seasonal_closure_run import SeasonalClosureRun


class SeasonalAttractionClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalAttraction.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return SeasonalClosureRun.check(
         database,
         today,
         SeasonalAttractionRampDownOnWebsiteNotInAppChecker.check_schedules,
         SeasonalAttractionRampUpOnWebsiteNotInAppChecker.check_schedules,
         SeasonalAttractionInAppNotOnWebsiteChecker.check_schedules,
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalAttractionClosureChecker.main() )
