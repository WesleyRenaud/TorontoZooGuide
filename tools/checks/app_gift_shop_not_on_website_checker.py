from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .check_report import CheckReport
from .gift_shop_catalogue import GiftShopCatalogue


class AppGiftShopNotOnWebsiteChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.giftShopList.description' )
      )


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      app_listings = GiftShopCatalogue.load_gift_shops( database )
      website_listings = GiftShopCatalogue.website_listings(
         GiftShopCatalogue.fetch_website_gift_shops()
      )
      app_only = [
         GiftShopCatalogue.app_line( listing.name )
         for listing in GiftShopCatalogue.missing( app_listings, website_listings )
      ]

      print( CheckReport.heading( 'giftShopList', today ) )
      print()
      CheckReport.print_category( 'checks.appOnly', app_only )
      return len( app_only )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( AppGiftShopNotOnWebsiteChecker.main() )
