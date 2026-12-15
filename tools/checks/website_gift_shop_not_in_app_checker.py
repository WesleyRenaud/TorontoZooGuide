from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from .catalogue_list_run import CatalogueListRun
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .gift_shop_catalogue import GiftShopCatalogue


class WebsiteGiftShopNotInAppChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.giftShopList.description' )
      )


   @staticmethod
   def lines( database: Path, _today: date ) -> list[ str ]:
      app_listings = GiftShopCatalogue.load_gift_shops( database )
      website_listings = GiftShopCatalogue.website_listings(
         GiftShopCatalogue.fetch_website_gift_shops()
      )
      return [
         GiftShopCatalogue.website_line( listing )
         for listing in GiftShopCatalogue.missing( website_listings, app_listings )
      ]


   @classmethod
   def check_lists( cls, database: Path, today: date ) -> int:
      return CatalogueListRun.check(
         database,
         today,
         cls.lines,
         'giftShopList',
         'checks.websiteOnly',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_lists )


if __name__ == '__main__':
   raise SystemExit( WebsiteGiftShopNotInAppChecker.main() )
