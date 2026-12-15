from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .app_gift_shop_not_on_website_checker import AppGiftShopNotOnWebsiteChecker
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .website_gift_shop_not_in_app_checker import WebsiteGiftShopNotInAppChecker


class GiftShopListChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.giftShopList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return (
         WebsiteGiftShopNotInAppChecker.check_lists( database, today )
         + AppGiftShopNotOnWebsiteChecker.check_lists( database, today )
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( GiftShopListChecker.main() )
