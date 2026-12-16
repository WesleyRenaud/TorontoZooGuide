from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from api.app_string_provider import AppStringProvider
from api.database_connection_provider import DatabaseConnectionProvider
from api.giftshops.data_access.gift_shop_provider import GiftShopProvider
from api.giftshops.data_access.gift_shop_schedule_record import GiftShopScheduleRecord
from api.shared.peak_months import PeakMonths
from .check_args_parser import CheckArgsParser
from .check_main import CheckMain
from .gift_shop_card import GiftShopCard
from .gift_shop_catalogue import GiftShopCatalogue
from .gift_shop_listing import GiftShopListing
from .opening_window_run import OpeningWindowRun
from tools.fix.gift_shop_window_fixer import GiftShopWindowFixer


class GiftShopWindowChecker():
   @classmethod
   def parse_args( cls ) -> argparse.Namespace:
      return CheckArgsParser.parse(
         AppStringProvider.format( 'reports.giftShopWindow.description' )
      )


   @classmethod
   def load_schedules( cls, database: Path ) -> list[ GiftShopScheduleRecord ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return GiftShopProvider.fetch_gift_shop_schedule_records( connection )
      finally:
         connection.close()


   @classmethod
   def listed_names(
         cls,
         card: GiftShopCard,
         listings: list[ GiftShopListing ] ) -> list[ str ]:
      website = GiftShopListing( name=card.title )
      return next(
         (
            [ listing.name ]
            for listing in listings
            if listing == website
         ),
         [],
      )


   @classmethod
   def load_months( cls, database: Path ) -> dict[ str, PeakMonths ]:
      connection = DatabaseConnectionProvider.open( str( database ) )

      try:
         return GiftShopProvider.fetch_peak_months( connection )
      finally:
         connection.close()


   @classmethod
   def check_schedules( cls, database: Path, today: date ) -> int:
      return OpeningWindowRun.check(
         database,
         today,
         GiftShopCatalogue.load_gift_shops,
         GiftShopCatalogue.fetch_website_gift_shops,
         cls.listed_names,
         cls.load_schedules,
         cls.load_months,
         lambda card: card.status,
         'gift_shop',
         GiftShopCatalogue.app_line,
         GiftShopWindowFixer.apply,
         'giftShopWindow',
      )


   @classmethod
   def main( cls ) -> int:
      return CheckMain.run( cls.check_schedules )


if __name__ == '__main__':
   raise SystemExit( GiftShopWindowChecker.main() )
