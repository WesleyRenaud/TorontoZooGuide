from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .seasonal_gift_shop_in_app_not_on_website_checker import SeasonalGiftShopInAppNotOnWebsiteChecker
from .seasonal_gift_shop_ramp_down_on_website_not_in_app_checker import SeasonalGiftShopRampDownOnWebsiteNotInAppChecker
from .seasonal_gift_shop_ramp_up_on_website_not_in_app_checker import SeasonalGiftShopRampUpOnWebsiteNotInAppChecker


class SeasonalGiftShopClosureChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.seasonalGiftShop.description' )
      )


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return (
         SeasonalGiftShopRampDownOnWebsiteNotInAppChecker.check_schedules( database, today )
         + SeasonalGiftShopRampUpOnWebsiteNotInAppChecker.check_schedules( database, today )
         + SeasonalGiftShopInAppNotOnWebsiteChecker.check_schedules( database, today )
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( SeasonalGiftShopClosureChecker.main() )
