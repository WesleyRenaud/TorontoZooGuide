from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_gift_shop_comparison import SeasonalGiftShopComparison
from .seasonal_ramp_down_run import SeasonalRampDownRun
from tools.fix.seasonal_gift_shop_closed_until_month_fixer import SeasonalGiftShopClosedUntilMonthFixer


class SeasonalGiftShopRampDownOnWebsiteNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalGiftShop.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return SeasonalRampDownRun.check(
         database,
         today,
         SeasonalGiftShopComparison.load_seasonal_gift_shops,
         SeasonalGiftShopComparison.fetch_closed_for_season_gift_shops,
         SeasonalGiftShopComparison.missed_website_gift_shops,
         SeasonalGiftShopComparison.missed_unmatched_listings,
         SeasonalGiftShopClosedUntilMonthFixer.fix,
         'seasonalGiftShop',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalGiftShopRampDownOnWebsiteNotInAppChecker.main() )
