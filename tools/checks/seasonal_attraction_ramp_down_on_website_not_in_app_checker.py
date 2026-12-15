from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_attraction_comparison import SeasonalAttractionComparison
from .seasonal_ramp_down_run import SeasonalRampDownRun
from tools.fix.seasonal_attraction_closed_until_month_fixer import SeasonalAttractionClosedUntilMonthFixer


class SeasonalAttractionRampDownOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalAttraction.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return SeasonalRampDownRun.check(
         database,
         today,
         SeasonalAttractionComparison.load_seasonal_attractions,
         SeasonalAttractionComparison.fetch_closed_for_season_attractions,
         SeasonalAttractionComparison.missed_website_attractions,
         SeasonalAttractionComparison.missed_unmatched_listings,
         SeasonalAttractionClosedUntilMonthFixer.fix,
         'seasonalAttraction',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalAttractionRampDownOnWebsiteNotInAppChecker.main() )
