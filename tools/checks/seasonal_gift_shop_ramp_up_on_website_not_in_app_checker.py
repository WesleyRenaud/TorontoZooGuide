from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .constants import Constants
from .seasonal_gift_shop_comparison import SeasonalGiftShopComparison
from tools.fix.seasonal_gift_shop_closed_week_fixer import SeasonalGiftShopClosedWeekFixer


class SeasonalGiftShopRampUpOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalGiftShop.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      if today.month in Constants.WEBSITE_NOT_IN_APP_SEASON_MONTHS:
         return 0

      gift_shops = SeasonalGiftShopComparison.load_seasonal_gift_shops( database )
      listings = SeasonalGiftShopComparison.fetch_closed_for_season_gift_shops( today )
      lines = SeasonalGiftShopClosedWeekFixer.fix(
         database,
         today,
         SeasonalGiftShopComparison.week_extension_names( listings, gift_shops, today ),
      )
      unmatched = SeasonalGiftShopComparison.missed_unmatched_listings( listings, gift_shops )

      print( CheckReport.heading( 'seasonalGiftShop', today ) )
      print()
      CheckReport.print_category( 'checks.closedForSeasonReturningSoon', lines )
      CheckReport.print_category( 'checks.closedForSeasonWebsiteOnly', unmatched )
      return len( unmatched )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalGiftShopRampUpOnWebsiteNotInAppChecker.main() )
