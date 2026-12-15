from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_attraction_comparison import SeasonalAttractionComparison
from .seasonal_ramp_up_run import SeasonalRampUpRun
from tools.fix.seasonal_attraction_closed_week_fixer import SeasonalAttractionClosedWeekFixer


class SeasonalAttractionRampUpOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalAttraction.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return SeasonalRampUpRun.check(
         database,
         today,
         SeasonalAttractionComparison.load_seasonal_attractions,
         SeasonalAttractionComparison.fetch_closed_for_season_attractions,
         SeasonalAttractionComparison.week_extension_names,
         SeasonalAttractionComparison.missed_unmatched_listings,
         SeasonalAttractionClosedWeekFixer.fix,
         'seasonalAttraction',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalAttractionRampUpOnWebsiteNotInAppChecker.main() )
